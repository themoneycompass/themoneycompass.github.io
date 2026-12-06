// Topic search for the home page. Filters the topic cards as the user types.
(function () {
  var search = document.getElementById("search");
  var cards = document.querySelectorAll("#categories .card");
  if (!search || !cards.length) return;

  search.addEventListener("input", function () {
    var term = this.value.trim().toLowerCase();
    cards.forEach(function (card) {
      var content = card.textContent.toLowerCase();
      card.style.display = content.indexOf(term) !== -1 ? "" : "none";
    });
  });
})();
