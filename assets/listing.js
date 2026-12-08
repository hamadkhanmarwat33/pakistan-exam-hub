/* Pakistan Exam Hub listing sort: Latest / Oldest / A-Z on [data-sortable] grids.
   Cards carry data-title, data-published, data-updated. Server order is latest-first. */
(function () {
  "use strict";
  document.querySelectorAll("select[data-sort-for]").forEach(function (select) {
    var grid = document.getElementById(select.getAttribute("data-sort-for"));
    if (!grid) return;
    select.addEventListener("change", function () {
      var mode = select.value;
      var items = Array.prototype.slice.call(grid.children);
      items.sort(function (a, b) {
        if (mode === "az") {
          return (a.getAttribute("data-title") || "").localeCompare(b.getAttribute("data-title") || "");
        }
        var da = a.getAttribute("data-updated") || a.getAttribute("data-published") || "";
        var db = b.getAttribute("data-updated") || b.getAttribute("data-published") || "";
        if (da !== db) return mode === "oldest" ? (da < db ? -1 : 1) : (da > db ? -1 : 1);
        return (a.getAttribute("data-title") || "").localeCompare(b.getAttribute("data-title") || "");
      });
      items.forEach(function (el) { grid.appendChild(el); });
    });
  });
})();
