// This source is embedded at generation time so the catalog remains one offline file.
const search = /** @type {HTMLInputElement} */ (
  document.querySelector("#search")
);
const domain = /** @type {HTMLSelectElement} */ (
  document.querySelector("#domain")
);
const cards = [...document.querySelectorAll("article")];
const count = /** @type {HTMLElement} */ (document.querySelector("#count"));
const empty = /** @type {HTMLElement} */ (document.querySelector("#empty"));
const clear = /** @type {HTMLButtonElement} */ (
  document.querySelector("#clear")
);
const normalized = cards.map((card) => card.textContent.toLocaleLowerCase());
function filter() {
  const words = search.value
    .trim()
    .toLocaleLowerCase()
    .split(/\s+/)
    .filter(Boolean);
  let visible = 0;
  cards.forEach((card, i) => {
    const match =
      (!domain.value || card.dataset.category === domain.value) &&
      words.every((word) => normalized[i].includes(word));
    card.hidden = !match;
    if (match) visible++;
  });
  count.textContent = `${visible} of ${cards.length} projects`;
  empty.hidden = visible !== 0;
}
search.addEventListener("input", filter);
domain.addEventListener("change", filter);
clear.addEventListener("click", () => {
  search.value = "";
  domain.value = "";
  filter();
  search.focus();
});
filter();
