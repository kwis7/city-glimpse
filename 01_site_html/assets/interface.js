(function () {
  const TOPIC_NAMES = {
    0: "Local Politics & Voting",
    1: "Community Life & Work",
    2: "Crime & Incidents",
    3: "Local Events & Meetups",
    4: "Social Issues & Rights",
    5: "Nostalgia & City History",
    6: "Policing, Rants & Controversies",
    7: "Food & Recommendations",
    8: "Traffic Complaints & Rants",
    9: "Newcomers & Moving",
    10: "Housing & Services Help",
  };

  const POSITIVE = new Set([
    "awesome",
    "best",
    "calm",
    "clean",
    "cool",
    "easy",
    "excellent",
    "favorite",
    "fine",
    "friendly",
    "good",
    "great",
    "helpful",
    "love",
    "nice",
    "quiet",
    "recommend",
  ]);

  const NEGATIVE = new Set([
    "bad",
    "busy",
    "complaint",
    "crowded",
    "difficult",
    "hate",
    "issue",
    "loud",
    "problem",
    "rough",
    "terrible",
    "worst",
  ]);

  function scoreSentiment(text) {
    const words = new Set(
      String(text || "")
        .toLowerCase()
        .match(/[a-z]+/g) || [],
    );
    let positive = 0;
    let negative = 0;
    words.forEach((word) => {
      if (POSITIVE.has(word)) positive += 1;
      if (NEGATIVE.has(word)) negative += 1;
    });
    if (positive === 0 && negative === 0) return 0;
    return (positive - negative) / (positive + negative);
  }

  function parseLocation(value) {
    if (!value || value === "[]" || value === "nan" || value === "None") {
      return "General Discussion";
    }
    const text = String(value).trim();
    if (text.startsWith("[") && text.endsWith("]")) {
      return (
        text
          .slice(1, -1)
          .split(",")
          .map((item) => item.trim().replace(/^['"]|['"]$/g, ""))
          .filter(Boolean)
          .join(", ") || "General Discussion"
      );
    }
    return text.replace(/['"]/g, "");
  }

  function mergeRows(topicRows, locationRows) {
    if (!Array.isArray(topicRows) || !topicRows.length)
      throw new Error("Topics CSV: include at least one conversation row.");
    topicRows = topicRows.map((row) => ({
      ...row,
      text_id: row.text_id == null ? "" : String(row.text_id).trim(),
      author: row.author == null ? "" : String(row.author).trim(),
    }));
    locationRows = locationRows.map((row) => ({
      ...row,
      text_id: row.text_id == null ? "" : String(row.text_id).trim(),
    }));
    function validate(rows, kind, fields) {
      const seen = new Set();
      rows.forEach((row, i) => {
        fields.forEach((field) => {
          if (row[field] == null || !String(row[field]).trim())
            throw new Error(`${kind}, row ${i + 2}: ${field} is required.`);
        });
        if (seen.has(row.text_id))
          throw new Error(
            `${kind}, row ${i + 2}: duplicate text_id ${row.text_id}. Use one row per ID.`,
          );
        seen.add(row.text_id);
      });
    }
    validate(topicRows, "Topics CSV", [
      "text_id",
      "author",
      "full_post_text",
      "dominant_topic",
    ]);
    validate(locationRows, "Locations CSV", ["text_id"]);
    const locationsById = new Map();
    locationRows.forEach((row) => {
      if (!("location" in row) && !("locations" in row))
        throw new Error("Locations CSV: missing location or locations column.");
      const location = String(row.location || "").trim()
        ? row.location
        : row.locations || "";
      locationsById.set(row.text_id, location);
    });
    return topicRows
      .filter((row) => row.author !== "[deleted]")
      .map((row) => {
        const dominantTopic = Number(row.dominant_topic);
        const contribution =
          row.topic_contribution == null ||
          String(row.topic_contribution).trim() === ""
            ? 0
            : Number(row.topic_contribution);
        if (
          !Number.isFinite(contribution) ||
          contribution < 0 ||
          contribution > 1
        )
          throw new Error(
            `Topics CSV, ID ${row.text_id}: topic_contribution must be finite and between 0 and 1.`,
          );
        if (!Number.isInteger(dominantTopic) || dominantTopic < 0)
          throw new Error(
            `Topics CSV, ID ${row.text_id}: dominant_topic must be a nonnegative integer.`,
          );
        const sentiment =
          row.sentiment_score == null ||
          String(row.sentiment_score).trim() === ""
            ? scoreSentiment(row.full_post_text)
            : Number(row.sentiment_score);
        if (!Number.isFinite(sentiment) || sentiment < -1 || sentiment > 1)
          throw new Error(
            `Topics CSV, ID ${row.text_id}: sentiment_score must be finite and between -1 and 1.`,
          );
        return {
          ...row,
          dominant_topic: Number.isFinite(dominantTopic) ? dominantTopic : null,
          topic_contribution: contribution,
          _sentiment_supplied:
            row.sentiment_score != null &&
            String(row.sentiment_score).trim() !== "",
          location:
            (String(locationsById.get(row.text_id) || "").trim()
              ? locationsById.get(row.text_id)
              : "") ||
            (String(row.location || "").trim()
              ? row.location
              : row.locations || ""),
          sentiment_score: sentiment,
        };
      });
  }

  function topicInfluence(data, topicId) {
    const counts = new Map();
    data.forEach((row) => {
      if (topicId === null || row.dominant_topic === topicId) {
        counts.set(row.author, (counts.get(row.author) || 0) + 1);
      }
    });
    return counts;
  }

  function filterByKeyword(data, keyword) {
    const query = String(keyword || "")
      .trim()
      .toLowerCase();
    if (!query) return data;
    return data.filter((row) => {
      return (
        String(row.location || "")
          .toLowerCase()
          .includes(query) ||
        String(row.full_post_text || "")
          .toLowerCase()
          .includes(query)
      );
    });
  }

  function filterByTopic(data, topicId) {
    if (
      topicId === null ||
      topicId === undefined ||
      topicId === "" ||
      topicId === "all"
    )
      return data;
    return data.filter((row) => row.dominant_topic === Number(topicId));
  }

  function search(data, options = {}) {
    if (
      typeof options.topicId === "boolean" ||
      typeof options.limit === "boolean"
    )
      throw new Error("topicId and limit must not be boolean.");
    if (typeof options.topicId === "string")
      options = { ...options, topicId: options.topicId.trim() };
    const topicId =
      options.topicId === null ||
      options.topicId === "all" ||
      options.topicId === "" ||
      options.topicId === undefined
        ? null
        : Number(options.topicId);
    const keyword = String(options.keyword || "").trim();
    const rankBy = options.rankBy || "sentiment";
    const limit = options.limit === undefined ? 10 : Number(options.limit);
    if (!Number.isInteger(limit) || limit < 1)
      throw new Error("limit must be a positive integer.");
    if (topicId !== null && (!Number.isInteger(topicId) || topicId < 0))
      throw new Error("topicId must be a nonnegative integer or all.");
    if (!["sentiment", "activity"].includes(rankBy)) {
      throw new Error("rankBy must be 'sentiment' or 'activity'.");
    }
    const influence = topicInfluence(data, topicId);
    let results = data.map((row) => ({
      ...row,
      topic_influence: influence.get(row.author) || 0,
    }));
    let matchScope = "global_feed";

    if (topicId !== null && keyword) {
      const topicFiltered = filterByTopic(results, topicId);
      const topicKeyword = filterByKeyword(topicFiltered, keyword);
      if (topicKeyword.length > 0) {
        results = topicKeyword;
        matchScope = "topic_keyword";
      } else {
        results = filterByKeyword(results, keyword);
        matchScope = "global_keyword_fallback";
      }
    } else if (topicId !== null) {
      results = filterByTopic(results, topicId);
      matchScope = "topic";
    } else if (keyword) {
      results = filterByKeyword(results, keyword);
      matchScope = "keyword";
    }

    const seen = new Set();
    const sorted = [...results].sort((a, b) => {
      if (rankBy === "activity") {
        return (
          b.topic_influence - a.topic_influence ||
          b.sentiment_score - a.sentiment_score ||
          (String(a.text_id) < String(b.text_id)
            ? -1
            : String(a.text_id) > String(b.text_id)
              ? 1
              : 0)
        );
      }
      return (
        b.sentiment_score - a.sentiment_score ||
        b.topic_influence - a.topic_influence ||
        (String(a.text_id) < String(b.text_id)
          ? -1
          : String(a.text_id) > String(b.text_id)
            ? 1
            : 0)
      );
    });

    const deduped = [];
    sorted.forEach((row) => {
      const key = row.full_post_text || row.text_id;
      if (!seen.has(key)) {
        seen.add(key);
        deduped.push({ ...row, match_scope: matchScope });
      }
    });
    return deduped.slice(0, limit);
  }

  function summarizeTargets(data, targets, names = TOPIC_NAMES) {
    return Object.entries(targets)
      .map(([name, keywords]) => {
        const subset = data.filter((row) =>
          keywords.some(
            (keyword) => filterByKeyword([row], keyword).length > 0,
          ),
        );
        if (subset.length === 0) return null;
        const topicCounts = new Map();
        const authorCounts = new Map();
        let sentimentTotal = 0;
        subset.forEach((row) => {
          topicCounts.set(
            row.dominant_topic,
            (topicCounts.get(row.dominant_topic) || 0) + 1,
          );
          authorCounts.set(row.author, (authorCounts.get(row.author) || 0) + 1);
          sentimentTotal += row.sentiment_score;
        });
        const primaryTopic = [...topicCounts.entries()].sort(
          (a, b) => b[1] - a[1],
        )[0][0];
        const topAuthor = [...authorCounts.entries()].sort(
          (a, b) => b[1] - a[1],
        )[0];
        return {
          name,
          mentions: subset.length,
          primaryTopic: `${primaryTopic}: ${names[primaryTopic] || `Topic ${primaryTopic}`}`,
          avgSentiment: sentimentTotal / subset.length,
          topExpert: `${topAuthor[0]} (${topAuthor[1]} interactions)`,
        };
      })
      .filter(Boolean);
  }

  function parseCSV(text) {
    text = String(text).replace(/^\uFEFF/, "");
    const rows = [];
    let row = [];
    let value = "";
    let inQuotes = false;
    for (let index = 0; index < text.length; index += 1) {
      const char = text[index];
      const next = text[index + 1];
      if (char === '"' && inQuotes && next === '"') {
        value += '"';
        index += 1;
      } else if (char === '"') {
        inQuotes = !inQuotes;
      } else if (char === "," && !inQuotes) {
        row.push(value);
        value = "";
      } else if ((char === "\n" || char === "\r") && !inQuotes) {
        if (char === "\r" && next === "\n") index += 1;
        row.push(value);
        if (row.some((cell) => cell !== "")) rows.push(row);
        row = [];
        value = "";
      } else {
        value += char;
      }
    }
    if (inQuotes) throw new Error("CSV: unclosed quoted field.");
    row.push(value);
    if (row.some((cell) => cell !== "")) rows.push(row);
    const headers = rows.shift() || [];
    if (
      !headers.length ||
      headers.some((h) => !h.trim()) ||
      new Set(headers).size !== headers.length
    )
      throw new Error("CSV: provide unique, nonempty column headers.");
    rows.forEach((cells, i) => {
      if (cells.length !== headers.length)
        throw new Error(
          `CSV, row ${i + 2}: expected ${headers.length} fields; found ${cells.length}. Quote text containing commas.`,
        );
    });
    return rows.map((cells) =>
      Object.fromEntries(
        headers.map((header, index) => [header, cells[index] || ""]),
      ),
    );
  }

  const CityGuide = {
    TOPIC_NAMES,
    mergeRows,
    parseCSV,
    parseLocation,
    search,
    scoreSentiment,
    summarizeTargets,
  };

  window.CityGuide = CityGuide;
})();
