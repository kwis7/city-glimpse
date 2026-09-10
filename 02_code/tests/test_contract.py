"""Shared browser/Python contract and malformed-input regression checks."""
import json
from pathlib import Path
import tempfile
import unittest
import sys
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from city_glimpse import load_city_data, search_smart_guide, suggest_topic_labels

FIXTURE = Path(__file__).resolve().parents[1] / 'fixtures/interface_golden.json'

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads(FIXTURE.read_text())

    def load(self, rows=None, locations=None):
        with tempfile.TemporaryDirectory() as directory:
            topics = Path(directory) / 'topics.csv'
            annotations = Path(directory) / 'locations.csv'
            pd.DataFrame(self.fixture['topics'] if rows is None else rows).to_csv(topics,index=False)
            pd.DataFrame(self.fixture['locations'] if locations is None else locations).to_csv(annotations,index=False)
            return load_city_data(topics, annotations)

    def test_shared_golden(self):
        data = self.load()
        self.assertEqual(data.sentiment_score.tolist(),self.fixture['expectedScores'])
        self.assertEqual(data.topic_contribution.tolist(),self.fixture['expectedContributions'])
        self.assertEqual(data.location.tolist(),self.fixture['expectedLocations'])
        for query in self.fixture['queries']:
            options={ {'topicId':'topic_id','rankBy':'rank_by'}.get(k,k):v for k,v in query['options'].items() }
            result=search_smart_guide(data,**options)
            self.assertEqual(result.text_id.tolist(),query['expectedIds'])
            self.assertTrue((result.match_scope == query['expectedScope']).all())

    def test_invalid_required_values(self):
        for column in ('text_id','author','full_post_text','dominant_topic'):
            for invalid in ('', '   ', None):
                with self.subTest(column=column,value=invalid):
                    rows=[dict(self.fixture['topics'][0],**{column:invalid})]
                    with self.assertRaises(ValueError): self.load(rows)
        for column,values in {'dominant_topic':[-1,1.5,'oops','inf'], 'sentiment_score':['NaN','inf',1.01,-1.01,'oops']}.items():
            for invalid in values:
                with self.subTest(column=column,value=invalid):
                    with self.assertRaises(ValueError): self.load([dict(self.fixture['topics'][0],**{column:invalid})])

    def test_duplicates_rejected_on_both_sides(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'): self.load(self.fixture['topics']*2)
        with self.assertRaisesRegex(ValueError,'Duplicate'): self.load(locations=self.fixture['locations']*2)

    def test_limit_and_topic_validation(self):
        data=self.load()
        for limit in (0,-1,1.5,True,'2'):
            with self.assertRaises(ValueError): search_smart_guide(data,limit=limit)
        for topic in (-1,1.5,True,'oops'):
            with self.assertRaises(ValueError): search_smart_guide(data,topic_id=topic)
        for topic in (None,'','all'):
            self.assertEqual(search_smart_guide(data,topic_id=topic).text_id.tolist(),['c','b','d'])

    def test_contribution_numeric_order_and_validation(self):
        rows=[dict(self.fixture['topics'][i], topic_contribution=value) for i,value in enumerate(('9e-1','0.95',''))]
        data=self.load(rows)
        self.assertEqual(data.topic_contribution.tolist(),[0.9,0.95,0.0])
        data.loc[1,'full_post_text']='Higher contribution cafe record'
        labels=suggest_topic_labels(data)
        self.assertEqual(labels[7]['representative_examples'][0],'Higher contribution cafe record')
        for value in ('nan','inf','oops',-0.01,1.01):
            with self.assertRaisesRegex(ValueError,'topic_contribution'):
                self.load([dict(rows[0],topic_contribution=value)])

    def test_original_location_alias_and_precedence(self):
        rows=[dict(self.fixture['topics'][0],location='   ',locations='alias'),
              dict(self.fixture['topics'][1],locations='ignored')]
        data=self.load(rows,locations=[dict(text_id='unmatched',location='elsewhere')])
        self.assertEqual(data.location.tolist(),['alias','retained'])
