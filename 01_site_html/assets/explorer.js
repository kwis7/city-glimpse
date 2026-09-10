(function () {
  "use strict";
  const api = window.CityGuide,
    cities = window.CityGlimpseCities;
  const $ = (id) => document.getElementById(id);
  const escape = (value) =>
    String(value).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  let state = { data: [], config: null };
  const mobile = window.matchMedia("(max-width: 650px)");
  const syncExplorer = () => {
    $("linkedExplorer").open = !mobile.matches;
  };
  syncExplorer();
  mobile.addEventListener("change", syncExplorer);
  const topicName = (id) => state.config.topicNames[id] || `Topic ${id}`;
  const placesOf = (row) =>
    api
      .parseLocation(row.location)
      .split(",")
      .map((x) => x.trim())
      .filter((x) => x && x !== "General Discussion");
  const matches = (row, query) =>
    [row.location, row.full_post_text].some((x) =>
      String(x || "")
        .toLowerCase()
        .includes(query.toLowerCase()),
    );
  function configure(config) {
    if (
      !config ||
      typeof config !== "object" ||
      Array.isArray(config) ||
      typeof config.city !== "string" ||
      !config.city.trim()
    )
      throw Error("City config: city must be a nonempty name.");
    const topicNames = config.topicNames || {},
      targets = config.targets || {},
      presets = config.presets || [];
    if (
      typeof topicNames !== "object" ||
      Array.isArray(topicNames) ||
      Object.entries(topicNames).some(
        ([k, v]) => !/^\d+$/.test(k) || typeof v !== "string" || !v.trim(),
      )
    )
      throw Error(
        "City config: topicNames must map integer IDs to nonempty labels.",
      );
    if (
      typeof targets !== "object" ||
      Array.isArray(targets) ||
      Object.values(targets).some(
        (v) =>
          !Array.isArray(v) ||
          !v.length ||
          v.some((x) => typeof x !== "string" || !x.trim()),
      )
    )
      throw Error(
        "City config: targets must map names to nonempty keyword arrays.",
      );
    if (
      !Array.isArray(presets) ||
      presets.some(
        (p) =>
          !p ||
          typeof p.label !== "string" ||
          typeof p.keyword !== "string" ||
          (p.topicId !== undefined &&
            p.topicId !== null &&
            (!Number.isInteger(Number(p.topicId)) || Number(p.topicId) < 0)),
      )
    )
      throw Error(
        "City config: presets require label, keyword and an optional nonnegative topicId.",
      );
    return { city: config.city, topicNames, targets, presets };
  }
  function renderDataset() {
    $("cityName").textContent = state.config.city;
    $("rankBy").querySelector('option[value="sentiment"]').textContent =
      state.data.some((r) => r._sentiment_supplied)
        ? "Sentiment signal"
        : "Lexical positivity";
    const topics = [...new Set(state.data.map((r) => r.dominant_topic))].sort(
      (a, b) => a - b,
    );
    $("topic").innerHTML =
      '<option value="all">All topics</option>' +
      topics
        .map((id) => `<option value="${id}">${escape(topicName(id))}</option>`)
        .join("");
    const places = [...new Set(state.data.flatMap(placesOf))].sort();
    $("metrics").innerHTML = [
      [state.data.length, "rows"],
      [new Set(state.data.map((r) => r.author)).size, "authors"],
      [places.length, "places"],
      [topics.length, "topics"],
    ]
      .map(
        ([n, label]) =>
          `<div class="mini-metric"><strong>${n}</strong><span>${label}</span></div>`,
      )
      .join("");
    $("places").innerHTML =
      '<button type="button" data-place="" aria-pressed="true">Everywhere <span>' +
      state.data.length +
      "</span></button>" +
      places
        .map(
          (place) =>
            `<button type="button" data-place="${escape(place)}" aria-pressed="false">${escape(place)} <span>${state.data.filter((r) => placesOf(r).includes(place)).length}</span></button>`,
        )
        .join("");
    $("presets").innerHTML = state.config.presets
      .map(
        (preset, i) =>
          `<button type="button" data-preset="${i}">${escape(preset.label)} ↗</button>`,
      )
      .join("");
    const summaries = api.summarizeTargets(
      state.data,
      state.config.targets,
      state.config.topicNames,
    );
    $("targetSummary").innerHTML = summaries.length
      ? summaries
          .map(
            (r) =>
              `<tr><td>${escape(r.name)}</td><td>${r.mentions}</td><td>${escape(r.primaryTopic)}</td><td>${r.avgSentiment.toFixed(2)}</td><td>${escape(r.topExpert.replace("interactions", "posts/comments"))}</td></tr>`,
          )
          .join("")
      : '<tr><td colspan="5">No configured targets with matching records.</td></tr>';
    renderResults();
  }
  function renderResults() {
    const keyword = $("keyword").value.trim(),
      topic = $("topic").value;
    const found = api.search(state.data, {
      topicId: topic,
      keyword,
      rankBy: $("rankBy").value,
      limit: Number($("limit").value),
    });
    const total = api.search(state.data, {
      topicId: topic,
      keyword,
      rankBy: $("rankBy").value,
      limit: Math.max(1, state.data.length),
    }).length;
    const scope = found[0]?.match_scope;
    const description = {
      global_feed: "Across all topics",
      topic: "Within the selected topic",
      keyword: "Text or place matches",
      topic_keyword: "Keyword matches within the selected topic",
      global_keyword_fallback:
        "No matches in the selected topic; expanded to all topics",
    };
    $("status").textContent = found.length
      ? `${found.length} of ${total} matching conversations shown · ${description[scope]}. Ranked by ${$("rankBy").value === "activity" ? "author participation" : state.data.some((r) => r._sentiment_supplied) ? "sentiment signal" : "lexical positivity"}; identical text shown once.`
      : "No matching conversations. Clear your keyword or choose another topic.";
    document
      .querySelectorAll("[data-place]")
      .forEach((b) =>
        b.setAttribute(
          "aria-pressed",
          String(b.dataset.place.toLowerCase() === keyword.toLowerCase()),
        ),
      );
    const counts = new Map();
    state.data
      .filter((r) => matches(r, keyword))
      .forEach((r) =>
        counts.set(r.dominant_topic, (counts.get(r.dominant_topic) || 0) + 1),
      );
    const max = Math.max(1, ...counts.values());
    $("topicLinks").innerHTML =
      [...counts]
        .sort((a, b) => b[1] - a[1] || a[0] - b[0])
        .map(
          ([id, n]) =>
            `<button type="button" data-topic="${id}" aria-pressed="${String(String(id) === topic)}">${escape(topicName(id))}<span>${n}</span><span class="bar" style="--width:${(n / max) * 100}%"></span></button>`,
        )
        .join("") || '<p class="fine">No topics match this keyword.</p>';
    $("results").innerHTML = found.length
      ? found
          .map((row) => {
            const fields = keyword
              ? ["location", "full_post_text"]
                  .filter((k) =>
                    String(row[k] || "")
                      .toLowerCase()
                      .includes(keyword.toLowerCase()),
                  )
                  .map((k) =>
                    k === "location" ? "place annotation" : "conversation text",
                  )
                  .join(" + ")
              : "No keyword filter";
            const score = row.sentiment_score;
            const sign =
              score > 0.25
                ? "positive"
                : score < -0.25
                  ? "negative"
                  : "neutral";
            const supplied = row._sentiment_supplied;
            return `<article class="result-card"><div class="result-topline"><span>${escape(api.parseLocation(row.location))}</span><span>${escape(topicName(row.dominant_topic))}</span></div><p>${escape(row.full_post_text)}</p><div class="result-meta"><span>u/${escape(row.author)}</span><span class="${sign}">${supplied ? "Input score" : "Lexical score"} ${score.toFixed(2)}</span><span>${row.topic_influence} posts/comments by author ${topic === "all" ? "overall" : "in selected topic"}</span></div><details><summary>Why this result?</summary><div class="evidence"><p><strong>Match:</strong> ${escape(fields)}${keyword ? " for “" + escape(keyword) + "”" : ""}. ${escape(description[scope])}.</p><p><strong>Topic:</strong> ${row.dominant_topic} · ${escape(topicName(row.dominant_topic))}. Label supplied by ${escape(state.config.city)} configuration${state.config.topicNames[row.dominant_topic] ? "" : " (neutral fallback label)"}; topic assignment comes from the input table.</p><p><strong>Score:</strong> ${supplied ? "Supplied in the input CSV; word contributions are unavailable." : escape(scoreExplanation(row.full_post_text))} This signal does not understand negation or sarcasm and does not measure recommendation quality.</p><p><strong>Participation:</strong> ${row.topic_influence} rows by this author ${topic === "all" ? "in the full dataset" : "in selected topic " + escape(topicName(topic))}, before keyword filtering. This is frequency, not expertise.</p><p><strong>Record:</strong> ${escape(row.text_id)}${row.target_id ? " · replies to " + escape(row.target_id) : " · no reply target supplied"}.</p></div></details></article>`;
          })
          .join("")
      : '<div class="empty-state"><h3>No conversation found.</h3><p>Try a shorter keyword, select Everywhere, or switch the sample city.</p><button type="button" id="emptyReset" class="secondary">Show all conversations</button></div>';
    if ($("emptyReset")) $("emptyReset").onclick = clear;
  }
  function scoreExplanation(text) {
    const pos = new Set(
      "awesome best calm clean cool easy excellent favorite fine friendly good great helpful love nice quiet recommend".split(
        " ",
      ),
    );
    const neg = new Set(
      "bad busy complaint crowded difficult hate issue loud problem rough terrible worst".split(
        " ",
      ),
    );
    const words = [...new Set(text.toLowerCase().match(/[a-z]+/g) || [])];
    const p = words.filter((w) => pos.has(w)),
      n = words.filter((w) => neg.has(w));
    return `Distinct positive words: ${p.join(", ") || "none"}; negative words: ${n.join(", ") || "none"}. ${p.length + n.length ? `(${p.length} − ${n.length}) / (${p.length} + ${n.length}) = ${api.scoreSentiment(text).toFixed(2)}.` : "No word-list matches, so score = 0."}`;
  }
  function clear() {
    $("keyword").value = "";
    $("topic").value = "all";
    renderResults();
  }
  function activate(key) {
    const city = cities[key];
    state = {
      data: api.mergeRows(city.topics, city.locations),
      config: configure(city.config),
    };
    $("keyword").value = "";
    $("datasetLabel").textContent = "SYNTHETIC SAMPLE";
    $("importStatus").textContent = "";
    renderDataset();
  }
  $("searchForm").addEventListener("submit", (event) => {
    event.preventDefault();
    renderResults();
  });
  ["topic", "rankBy", "limit"].forEach((id) =>
    $(id).addEventListener("change", renderResults),
  );
  $("resetButton").addEventListener("click", clear);
  $("city").addEventListener("change", () => {
    if (cities[$("city").value]) activate($("city").value);
  });
  $("places").addEventListener("click", (event) => {
    const b = event.target.closest("[data-place]");
    if (!b) return;
    $("keyword").value = b.dataset.place;
    $("topic").value = "all";
    renderResults();
  });
  $("topicLinks").addEventListener("click", (event) => {
    const b = event.target.closest("[data-topic]");
    if (!b) return;
    $("topic").value = b.dataset.topic;
    renderResults();
  });
  $("presets").addEventListener("click", (event) => {
    const b = event.target.closest("[data-preset]");
    if (!b) return;
    const preset = state.config.presets[b.dataset.preset];
    $("keyword").value = preset.keyword;
    $("topic").value =
      preset.topicId === undefined || preset.topicId === null
        ? "all"
        : String(preset.topicId);
    renderResults();
  });
  $("downloads").innerHTML = Object.entries(cities)
    .map(
      ([key, c]) =>
        `<div><strong>${escape(c.config.city)} examples</strong><br>${[
          ["starting_data_with_topics.csv", "Conversations CSV"],
          ["location_annotations.csv", "Locations CSV"],
          ["city-config.json", "City config JSON"],
        ]
          .map(
            ([file, label]) =>
              `<a download href="assets/examples/${key}/${file}">${label}</a>`,
          )
          .join("")}</div>`,
    )
    .join("");
  async function read(file) {
    if (file.size > 5 * 1024 * 1024)
      throw Error(`${file.name}: exceeds the 5 MB limit.`);
    try {
      return await file.text();
    } catch (error) {
      throw Error(
        `${file.name}: could not read file. Choose a readable UTF-8 file.`,
      );
    }
  }
  $("loadFiles").addEventListener("click", async () => {
    const button = $("loadFiles"),
      message = $("importStatus");
    button.disabled = true;
    message.className = "";
    message.textContent = "Validating files…";
    try {
      const topicFile = $("topicFile").files[0],
        locationFile = $("locationFile").files[0],
        configFile = $("configFile").files[0];
      if (!topicFile)
        throw Error(
          "Choose a conversations CSV first. Download an example below for the required columns.",
        );
      async function csv(file) {
        try {
          return api.parseCSV(await read(file));
        } catch (e) {
          throw Error(`${file.name}: ${e.message}`);
        }
      }
      const topics = await csv(topicFile),
        locations = locationFile ? await csv(locationFile) : [];
      let config = {
        city: "Your city",
        topicNames: {},
        targets: {},
        presets: [],
      };
      if (configFile) {
        try {
          config = configure(JSON.parse(await read(configFile)));
        } catch (e) {
          throw Error(`${configFile.name}: ${e.message}`);
        }
      }
      let data;
      try {
        data = api.mergeRows(topics, locations);
      } catch (e) {
        throw Error(
          `${topicFile.name}${locationFile ? " / " + locationFile.name : ""}: ${e.message}`,
        );
      }
      state = { data, config };
      $("city").value = "custom";
      $("keyword").value = "";
      $("datasetLabel").textContent = "YOUR LOCAL DATA";
      renderDataset();
      message.textContent = `Loaded ${data.length} conversations for ${config.city}. Files were validated locally.`;
    } catch (error) {
      message.className = "error";
      message.textContent = `Import failed: ${error.message} Active dataset preserved.`;
    } finally {
      button.disabled = false;
    }
  });
  function openImportFromHash() {
    if (window.location.hash === "#import") {
      $("import").open = true;
      $("import").scrollIntoView();
    }
  }
  window.addEventListener("hashchange", openImportFromHash);
  activate("iowa");
  openImportFromHash();
})();
