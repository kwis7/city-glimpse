from pathlib import Path
import subprocess
import os
import shutil
import textwrap
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[2]
NODE = os.environ.get("NODE_BINARY") or shutil.which("node")


@unittest.skipUnless(NODE, "Node.js unavailable; set NODE_BINARY or install Node on PATH")
class SiteInterfaceTests(unittest.TestCase):
    def test_downloadable_and_builtin_city_examples_match(self) -> None:
        script = r"""
        const fs = require('fs');
        const path = require('path');
        const assert = require('assert');
        const root = process.argv[1];
        global.window = {};
        eval(fs.readFileSync(path.join(root, '01_site_html/assets/interface.js'), 'utf8'));
        eval(fs.readFileSync(path.join(root, '01_site_html/assets/cities.js'), 'utf8'));
        const read = (directory, file) => fs.readFileSync(path.join(directory, file), 'utf8');
        const normalized = directory => window.CityGuide.mergeRows(
          window.CityGuide.parseCSV(read(directory, 'starting_data_with_topics.csv')),
          window.CityGuide.parseCSV(read(directory, 'location_annotations.csv'))
        );
        for (const [city, sampleDirectory] of [['iowa', 'sample'], ['chicago', 'chicago']]) {
          const source = path.join(root, '03_sample_data', sampleDirectory);
          const download = path.join(root, '01_site_html/assets/examples', city);
          const builtin = window.CityGlimpseCities[city];
          const sourceRows = normalized(source);
          assert.deepStrictEqual(normalized(download), sourceRows, city + ' downloadable rows drift');
          assert.deepStrictEqual(window.CityGuide.mergeRows(builtin.topics, builtin.locations), sourceRows,
                                 city + ' built-in rows drift');
          const config = JSON.parse(read(source, 'city-config.json'));
          assert.deepStrictEqual(JSON.parse(read(download, 'city-config.json')), config,
                                 city + ' downloadable config drift');
          assert.deepStrictEqual(builtin.config, config, city + ' built-in config drift');
        }
        """
        subprocess.run([NODE, '-e', script, str(PROJECT_ROOT)], check=True)

    def test_shared_golden_contract(self) -> None:
        script = r"""
        const fs = require('fs');
        global.window = {};
        eval(fs.readFileSync(process.argv[1], 'utf8'));
        const fixture = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
        const data = window.CityGuide.mergeRows(fixture.topics, fixture.locations);
        const equal = (actual, expected) => {
          if (JSON.stringify(actual) !== JSON.stringify(expected))
            throw new Error(JSON.stringify({actual, expected}));
        };
        equal(data.map(row => row.sentiment_score), fixture.expectedScores);
        equal(data.map(row => row.topic_contribution), fixture.expectedContributions);
        equal(data.map(row => row.location), fixture.expectedLocations);
        for (const query of fixture.queries) {
          const results = window.CityGuide.search(data, query.options);
          equal(results.map(row => row.text_id), query.expectedIds);
          for (const row of results) equal(row.match_scope, query.expectedScope);
        }
        """
        subprocess.run([NODE, '-e', script,
                        str(PROJECT_ROOT / '01_site_html/assets/interface.js'),
                        str(PROJECT_ROOT / '02_code/fixtures/interface_golden.json')], check=True)

    def test_static_interface_searches_sample_data(self) -> None:
        interface_html = PROJECT_ROOT / "01_site_html" / "interface.html"
        sample_js = PROJECT_ROOT / "01_site_html" / "assets" / "sample-data.js"
        interface_js = PROJECT_ROOT / "01_site_html" / "assets" / "interface.js"

        self.assertTrue(interface_html.exists(), "01_site_html/interface.html should exist")
        self.assertTrue(sample_js.exists(), "01_site_html/assets/sample-data.js should exist")
        self.assertTrue(interface_js.exists(), "01_site_html/assets/interface.js should exist")

        script = textwrap.dedent(
            f"""
            const fs = require("fs");
            global.window = {{}};
            eval(fs.readFileSync({str(sample_js)!r}, "utf8"));
            eval(fs.readFileSync({str(interface_js)!r}, "utf8"));

            const data = window.CityGuide.mergeRows(
              window.CityGuideSample.topics,
              window.CityGuideSample.locations
            );
            const results = window.CityGuide.search(data, {{
              topicId: 7,
              keyword: "downtown",
              rankBy: "sentiment",
              limit: 5
            }});
            if (results.length !== 3) {{
              throw new Error(`Expected 3 downtown results, got ${{results.length}}`);
            }}
            if (results[0].match_scope !== "topic_keyword") {{
              throw new Error(`Unexpected match scope: ${{results[0].match_scope}}`);
            }}
            const fallback = window.CityGuide.search(data, {{
              topicId: 7,
              keyword: "farmers",
              rankBy: "activity",
              limit: 5
            }});
            if (fallback[0].match_scope !== "global_keyword_fallback") {{
              throw new Error(`Fallback did not mark global keyword search`);
            }}
            let invalidRankRejected = false;
            try {{
              window.CityGuide.search(data, {{ rankBy: "expertise" }});
            }} catch (error) {{
              invalidRankRejected = true;
            }}
            if (!invalidRankRejected) {{
              throw new Error("Legacy expertise rank should be rejected");
            }}
            """
        )

        subprocess.run([NODE, "-e", script], check=True)


if __name__ == "__main__":
    unittest.main()
