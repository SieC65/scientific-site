const filters = document.querySelector("#publication-filters");
const queryInput = document.querySelector("#publication-query");
const yearSelect = document.querySelector("#publication-year");
const status = document.querySelector("#publication-status");
const emptyState = document.querySelector("#no-publications");

function searchableText(value) {
  return value.toLowerCase()
    .normalize("NFKD")
    .replace(/\p{M}/gu, "")
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim();
}

const yearGroups = Array.from(document.querySelectorAll(".bib-year"), (group) => {
  const year = group.dataset.year;
  yearSelect.add(new Option(year, year));

  const entries = Array.from(group.querySelectorAll(".bib-entry"), (entry) => ({
    entry,
    text: searchableText([entry.textContent, entry.querySelector(".bib-link")?.href].join(" "))
  }));

  return { group, year, entries };
});

const total = yearGroups.reduce((count, { entries }) => count + entries.length, 0);

function updateResults() {
  const terms = searchableText(queryInput.value).split(" ").filter(Boolean);
  let visible = 0;

  for (const { group, year, entries } of yearGroups) {
    const yearMatches = !yearSelect.value || yearSelect.value === year;
    let hasResults = false;

    for (const { entry, text } of entries) {
      const matches = yearMatches && terms.every((term) => text.includes(term));
      entry.hidden = !matches;
      if (matches) {
        hasResults = true;
        visible += 1;
      }
    }

    group.hidden = !hasResults;
  }

  status.textContent = `${visible} of ${total} publications`;
  emptyState.hidden = visible !== 0;
}

queryInput.addEventListener("input", updateResults);
yearSelect.addEventListener("change", updateResults);
document.querySelector("#clear-filters").addEventListener("click", () => {
  queryInput.value = "";
  yearSelect.value = "";
  updateResults();
  queryInput.focus();
});

filters.hidden = false;
updateResults();
