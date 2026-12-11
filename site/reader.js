import { batches, textAt, versionAt } from "./engine.js";

const element = id => document.getElementById(id);
const search = element("article-search");
const index = element("article-index");
const picker = element("provision-picker");
const edition = element("edition");
const recorded = element("recorded");
const dateInput = element("reading-date");
const provision = element("provision");
const historyPanel = element("history");
const status = element("reader-status");
const language = document.documentElement.lang;
const languageSwitch = element("language-switch");
const alternate = languageSwitch?.getAttribute("href");

function updateLanguageLink() {
  if (alternate) languageSwitch.href = alternate + location.search + location.hash;
}

updateLanguageLink();
window.addEventListener("hashchange", updateLanguageLink);

function node(tag, content, className) {
  const value = document.createElement(tag);
  if (content !== undefined) value.textContent = content;
  if (className) value.className = className;
  return value;
}

function link(label, href) {
  const value = node("a", label);
  value.href = href;
  return value;
}

function provisionLabel(id) {
  if (id.startsWith("title_")) return "Titre " + id.slice(6).replace("_", " ");
  if (/^a\d/.test(id)) return "Article " + id.slice(1).replace("_", "-");
  if (id === "preamble") return "Préambule";
  return id;
}

function validDate(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value ?? "")) return false;
  const time = new Date(value + "T00:00:00Z");
  return Number.isFinite(time.getTime()) && time.toISOString().slice(0, 10) === value;
}

function searchKey(value) {
  return value.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
}

function readingURL(id, date) {
  const query = new URLSearchParams({article: id});
  if (date) query.set("date", date);
  return `?${query}#reader`;
}

function excerpt(text, className, tag = "div") {
  const value = node(tag, text, className);
  value.lang = "fr";
  return value;
}

function renderFindings(corpus, messages, displayDate) {
  const cards = corpus.findings.map(item => {
    const card = node("article", undefined, "finding");
    const header = node("div", undefined, "finding-head");
    const copy = language === "fr" ? item.fr : item;
    header.append(node("span", copy.where, "muted"), node("span", messages[item.grade], "tag"));
    card.append(header, node("h3", copy.title), node("p", copy.summary));

    const evidence = node("details");
    evidence.append(node("summary", messages.evidence));
    for (const quote of item.quotes) {
      const quoteBlock = node("blockquote");
      const source = Object.hasOwn(corpus.provisions, quote.id)
        ? link(provisionLabel(quote.id), readingURL(quote.id, quote.date ?? (quote.edition === "legi" ? corpus.latest : null)))
        : node("span", quote.id === "decree1962" ? messages.decree1962 : quote.id);
      if (quote.date) source.append(` · ${displayDate(quote.date)}`);
      if (quote.edition === "legi") source.append(" · DILA");
      quoteBlock.append(excerpt(quote.quote, "quotation"), source);
      evidence.append(quoteBlock);
    }
    for (const source of item.sources ?? []) {
      const row = node("p");
      row.append(link(language === "fr" ? source.label_fr : source.label, source.url));
      evidence.append(row);
    }
    card.append(evidence);
    return card;
  });
  element("findings-list").replaceChildren(...cards);
}

function start(corpus) {
  const messages = corpus.reader_copy[language];
  const dateFormatter = new Intl.DateTimeFormat(messages.locale, {dateStyle: "long", timeZone: "UTC"});
  const shortDateFormatter = new Intl.DateTimeFormat(messages.locale, {dateStyle: "medium", timeZone: "UTC"});
  const displayDate = (date, formatter = dateFormatter) => formatter.format(new Date(date + "T00:00:00Z"));
  const narrow = matchMedia("(max-width: 760px)");
  const updatePicker = () => { picker.open = !narrow.matches; };
  updatePicker();
  narrow.addEventListener("change", updatePicker);

  const query = new URLSearchParams(location.search);
  const requested = query.get("article");
  let selected = Object.hasOwn(corpus.provisions, requested) ? requested : "preamble";
  let date = validDate(query.get("date")) ? query.get("date") : corpus.latest;
  let conseil = !validDate(query.get("date"));
  const placeholder = node("option", messages.select);
  placeholder.value = "";
  recorded.append(placeholder);
  for (const day of Object.keys(corpus.versions).reverse()) {
    const option = node("option", displayDate(day, shortDateFormatter));
    option.value = day;
    recorded.append(option);
  }

  const body = id => textAt(corpus, id, date, conseil);
  const activeVersion = () => conseil ? corpus.latest : versionAt(corpus.versions, date);

  function renderIndex(focus) {
    const fragment = document.createDocumentFragment();
    const active = corpus.versions[activeVersion()] ?? [];
    const present = new Set(active);
    const all = [...active, ...Object.keys(corpus.provisions).filter(id => !present.has(id))];
    const term = searchKey(search.value.trim());
    let count = 0;
    for (const id of all) {
      const label = provisionLabel(id);
      const isPresent = present.has(id);
      if (term && ![label, id, isPresent && body(id)].some(value => value && searchKey(value).includes(term))) continue;
      const button = node("button", label, id.startsWith("title_") ? "title-row" : "");
      button.type = "button";
      button.dataset.provision = id;
      if (!isPresent) button.append(node("small", messages.absent));
      if (id === selected) button.setAttribute("aria-current", "true");
      button.addEventListener("click", () => {
        selected = id;
        render(!narrow.matches);
        if (narrow.matches) {
          picker.open = false;
          picker.querySelector("summary").focus();
        }
      });
      fragment.append(button);
      count++;
    }
    if (!count) fragment.append(node("p", messages.noMatches, "muted"));
    index.replaceChildren(fragment);
    if (focus) index.querySelector('[aria-current="true"]')?.focus({preventScroll: true});
  }

  function renderText() {
    const text = body(selected);
    const dateLabel = conseil ? `${messages.conseilEdition} · ${displayDate(corpus.latest)}` : displayDate(date);
    const heading = node("div", undefined, "article-head");
    const version = activeVersion();
    heading.append(node("p", dateLabel, "kicker"), node("h3", provisionLabel(selected)));
    if (!conseil && version && version !== date) {
      heading.append(node("p", messages.consolidation.replace("{date}", displayDate(version)), "muted"));
    }
    if (text === null) {
      provision.replaceChildren(heading, node("p", messages.absentOnDate, "muted"));
    } else {
      const articleText = node("div", undefined, "article-text");
      articleText.lang = "fr";
      for (const paragraph of text.split("\n\n")) articleText.append(node("p", paragraph));
      provision.replaceChildren(heading, articleText);
    }
  }

  function renderEdits(label, edits, day) {
    const detail = node("details", undefined, "history-batch");
    detail.append(node("summary", label));
    const content = node("div", undefined, "history-content");
    const citations = new Set(edits.flatMap(edit => edit.sources ?? []));
    for (const number of citations) {
      const revision = corpus.revisions[number];
      if (revision) content.append(link(`Loi n° ${number}`, revision.url));
    }
    const show = node("button", day ? messages.openDated : messages.openConseil, "secondary");
    show.type = "button";
    show.addEventListener("click", () => selectDate(day));
    content.append(show);
    for (const edit of edits) {
      const change = node("div", undefined, "change");
      if (edit.old) change.append(excerpt(edit.old, "removed", "del"));
      if (edit.new) change.append(excerpt(edit.new, "inserted", "ins"));
      content.append(change);
    }
    detail.append(content);
    return detail;
  }

  function renderHistory() {
    const rows = [node("h3", messages.history)];
    const record = corpus.provisions[selected];
    const adjustments = corpus.edition[selected]?.adjustments ?? [];
    if (adjustments.length) rows.push(renderEdits(messages.editionWording, adjustments, null));
    for (const [day, edits] of batches(record)) {
      const action = edits[0].op === "create" ? messages.created
        : edits[0].op === "omit" ? messages.repealed : messages.amended;
      rows.push(renderEdits(`${displayDate(day)} · ${action}`, edits, day));
    }
    if (record.original !== null) {
      const row = node("button", `${displayDate(corpus.original)} · ${messages.originalWording}`, "secondary");
      row.type = "button";
      row.addEventListener("click", () => selectDate(corpus.original));
      rows.push(row);
    }
    historyPanel.replaceChildren(...rows);
  }

  function render(focus = false, updateHistory = true) {
    edition.value = conseil ? "conseil" : "dated";
    dateInput.value = conseil ? corpus.latest : date;
    recorded.value = !conseil && Object.hasOwn(corpus.versions, date) ? date : "";
    const url = readingURL(selected, conseil ? null : date).split("#")[0];
    window.history.replaceState(null, "", url + location.hash);
    updateLanguageLink();
    renderIndex(focus);
    renderText();
    if (updateHistory) renderHistory();
  }

  function selectDate(day) {
    conseil = day === null;
    if (day !== null) date = day;
    status.textContent = "";
    render(false, false);
  }

  edition.addEventListener("change", () => selectDate(edition.value === "conseil" ? null : date));
  recorded.addEventListener("change", () => { if (recorded.value) selectDate(recorded.value); });
  dateInput.addEventListener("change", () => {
    if (validDate(dateInput.value)) selectDate(dateInput.value);
    else status.textContent = messages.invalidDate;
  });
  search.addEventListener("input", () => renderIndex());

  renderFindings(corpus, messages, displayDate);
  element("workspace").hidden = false;
  status.textContent = "";
  render();
  if (location.hash === "#reader") element("reader").scrollIntoView();
}

try {
  const response = await fetch(element("reader-script")?.dataset.corpus ?? "./corpus.json");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  start(await response.json());
} catch (error) {
  status.textContent = status.dataset.error ?? "The corpus could not be loaded. Serve site/dist over HTTP and reload.";
  console.error(error);
}
