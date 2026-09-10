window.CityGlimpseCities = {
  iowa: {
    config: {
      city: "Iowa City",
      topicNames: {
        0: "Local politics & voting",
        3: "Events & meetups",
        4: "Social issues & rights",
        7: "Food & recommendations",
        8: "Traffic",
        9: "Newcomers & moving",
      },
      targets: {
        Downtown: ["downtown"],
        "Prairie Lights": ["prairie lights"],
        "North Liberty": ["north liberty"],
        Deadwood: ["deadwood"],
      },
      presets: [
        {
          label: "A quiet afternoon",
          keyword: "downtown",
          topicId: 7,
        },
        {
          label: "Moving here",
          keyword: "",
          topicId: 9,
        },
        {
          label: "Weekend plans",
          keyword: "",
          topicId: 3,
        },
      ],
    },
    topics: [
      {
        text_id: "s001",
        author: "user_001",
        full_post_text:
          "Downtown coffee shops are quiet and friendly places for reading",
        dominant_topic: "7",
        topic_contribution: "0.84",
        timestamp: "2025-10-01T12:00:00+00:00",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "s002",
        author: "user_002",
        full_post_text:
          "Prairie Lights is my favorite bookstore cafe near downtown",
        dominant_topic: "7",
        topic_contribution: "0.79",
        timestamp: "2025-10-01T12:10:00+00:00",
        interaction_type: "reply_to_post",
        target_id: "s001",
      },
      {
        text_id: "s003",
        author: "user_003",
        full_post_text:
          "Walmart traffic was crowded and difficult during the weekend",
        dominant_topic: "8",
        topic_contribution: "0.71",
        timestamp: "2025-10-01T12:20:00+00:00",
        interaction_type: "reply_to_post",
        target_id: "s001",
      },
      {
        text_id: "s004",
        author: "user_004",
        full_post_text:
          "The farmers market is a great weekend event for newcomers",
        dominant_topic: "3",
        topic_contribution: "0.76",
        timestamp: "2025-10-02T09:00:00+00:00",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "s005",
        author: "user_005",
        full_post_text:
          "North Liberty housing advice was helpful for a newcomer",
        dominant_topic: "9",
        topic_contribution: "0.68",
        timestamp: "2025-10-02T09:20:00+00:00",
        interaction_type: "reply_to_post",
        target_id: "s004",
      },
      {
        text_id: "s006",
        author: "user_006",
        full_post_text:
          "City Hall voting meetings made local politics easier to follow",
        dominant_topic: "0",
        topic_contribution: "0.73",
        timestamp: "2025-10-03T18:00:00+00:00",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "s007",
        author: "user_007",
        full_post_text:
          "Coralville surveillance debates raised social rights concerns",
        dominant_topic: "4",
        topic_contribution: "0.66",
        timestamp: "2025-10-03T18:30:00+00:00",
        interaction_type: "reply_to_post",
        target_id: "s006",
      },
      {
        text_id: "s008",
        author: "user_008",
        full_post_text: "Deadwood had a great show and a friendly crowd",
        dominant_topic: "3",
        topic_contribution: "0.82",
        timestamp: "2025-10-04T21:00:00+00:00",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "s009",
        author: "user_009",
        full_post_text: "Hy-Vee grocery pickup was easy and helpful",
        dominant_topic: "7",
        topic_contribution: "0.75",
        timestamp: "2025-10-05T11:00:00+00:00",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "s010",
        author: "user_010",
        full_post_text: "New Pi has good produce and a calm co-op atmosphere",
        dominant_topic: "7",
        topic_contribution: "0.78",
        timestamp: "2025-10-05T11:15:00+00:00",
        interaction_type: "reply_to_post",
        target_id: "s009",
      },
      {
        text_id: "s011",
        author: "user_011",
        full_post_text: "Gabes concerts can be loud but fun for local events",
        dominant_topic: "3",
        topic_contribution: "0.69",
        timestamp: "2025-10-05T22:00:00+00:00",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "s012",
        author: "user_002",
        full_post_text:
          "Downtown recommendations helped me plan a quiet afternoon",
        dominant_topic: "7",
        topic_contribution: "0.81",
        timestamp: "2025-10-06T13:00:00+00:00",
        interaction_type: "reply_to_comment",
        target_id: "s002",
      },
    ],
    locations: [
      {
        text_id: "s001",
        locations: "['downtown']",
      },
      {
        text_id: "s002",
        locations: "['prairie lights', 'downtown']",
      },
      {
        text_id: "s003",
        locations: "['walmart']",
      },
      {
        text_id: "s004",
        locations: "['farmers market']",
      },
      {
        text_id: "s005",
        locations: "['north liberty']",
      },
      {
        text_id: "s006",
        locations: "['city hall']",
      },
      {
        text_id: "s007",
        locations: "['coralville']",
      },
      {
        text_id: "s008",
        locations: "['deadwood']",
      },
      {
        text_id: "s009",
        locations: "['hy-vee']",
      },
      {
        text_id: "s010",
        locations: "['new pi']",
      },
      {
        text_id: "s011",
        locations: "['gabes']",
      },
      {
        text_id: "s012",
        locations: "['downtown']",
      },
    ],
  },
  chicago: {
    config: {
      city: "Chicago",
      topicNames: {
        20: "Neighborhood food",
        21: "Getting around",
        22: "Parks & community",
      },
      targets: {
        "Logan Square": ["logan square"],
        Lakefront: ["lakefront"],
        "Hyde Park": ["hyde park"],
      },
      presets: [
        {
          label: "Neighborhood caf\u00e9s",
          keyword: "logan square",
          topicId: 20,
        },
        {
          label: "The daily commute",
          keyword: "",
          topicId: 21,
        },
        {
          label: "Time outside",
          keyword: "",
          topicId: 22,
        },
      ],
    },
    topics: [
      {
        text_id: "c001",
        author: "demo_001",
        full_post_text: "Logan Square has a quiet cafe with friendly staff.",
        dominant_topic: "20",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "c002",
        author: "demo_002",
        full_post_text:
          "The Logan Square bakery is good but crowded on Saturday.",
        dominant_topic: "20",
        interaction_type: "reply_to_post",
        target_id: "c001",
      },
      {
        text_id: "c003",
        author: "demo_003",
        full_post_text:
          "Lakefront bus connections are difficult after the evening event.",
        dominant_topic: "21",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "c004",
        author: "demo_004",
        full_post_text: "I love the clean lakefront paths for an easy walk.",
        dominant_topic: "22",
        interaction_type: "reply_to_post",
        target_id: "c003",
      },
      {
        text_id: "c005",
        author: "demo_005",
        full_post_text:
          "Hyde Park has a great community garden and helpful neighbors.",
        dominant_topic: "22",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "c006",
        author: "demo_001",
        full_post_text:
          "Hyde Park traffic was busy but the train connection was easy.",
        dominant_topic: "21",
        interaction_type: "reply_to_post",
        target_id: "c005",
      },
      {
        text_id: "c007",
        author: "demo_002",
        full_post_text: "The Hyde Park lunch counter has a new menu.",
        dominant_topic: "20",
        interaction_type: "self_post",
        target_id: "",
      },
      {
        text_id: "c008",
        author: "demo_003",
        full_post_text: "Logan Square park is nice but loud during concerts.",
        dominant_topic: "22",
        interaction_type: "reply_to_post",
        target_id: "c007",
      },
    ],
    locations: [
      {
        text_id: "c001",
        locations: "logan square",
      },
      {
        text_id: "c002",
        locations: "logan square",
      },
      {
        text_id: "c003",
        locations: "lakefront",
      },
      {
        text_id: "c004",
        locations: "lakefront",
      },
      {
        text_id: "c005",
        locations: "hyde park",
      },
      {
        text_id: "c006",
        locations: "hyde park",
      },
      {
        text_id: "c007",
        locations: "hyde park",
      },
      {
        text_id: "c008",
        locations: "logan square",
      },
    ],
  },
};
