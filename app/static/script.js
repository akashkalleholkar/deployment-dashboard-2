/* ================================
   TABLE SEARCH (MAIN ROWS ONLY)
================================ */
function filterTable(tableId, searchValue) {
  const table = document.getElementById(tableId);
  const mainRows = table.querySelectorAll("tbody tr.main-row");

  searchValue = searchValue.toLowerCase();

  mainRows.forEach(row => {
    const detailRow = row.nextElementSibling;
    const rowText = row.innerText.toLowerCase();

    if (rowText.includes(searchValue)) {
      row.style.display = "";
    } else {
      row.style.display = "none";
      if (detailRow) detailRow.style.display = "none";
    }
  });
}

/* ================================
   EXPAND / COLLAPSE DETAIL ROW
================================ */
function toggleDetails(row) {
  const detailRow = row.nextElementSibling;
  if (!detailRow) return;

  detailRow.style.display =
    detailRow.style.display === "table-row" ? "none" : "table-row";
}

/* ================================
   SORT TABLE COLUMNS
================================ */
function sortTable(tableId, colIndex) {
  const table = document.getElementById(tableId);
  const tbody = table.tBodies[0];
  const rows = Array.from(tbody.querySelectorAll("tr.main-row"));

  const asc = table.dataset.sortOrder !== "asc";
  table.dataset.sortOrder = asc ? "asc" : "desc";

  rows.sort((a, b) => {
    let A = a.children[colIndex].innerText.trim();
    let B = b.children[colIndex].innerText.trim();

    const numA = parseFloat(A);
    const numB = parseFloat(B);

    if (!isNaN(numA) && !isNaN(numB)) {
      return asc ? numA - numB : numB - numA;
    }

    return asc ? A.localeCompare(B) : B.localeCompare(A);
  });

  rows.forEach(row => {
    const detail = row.nextElementSibling;
    tbody.appendChild(row);
    if (detail) tbody.appendChild(detail);
  });
}

/* ================================
   URL RANGE CHANGE (FUTURE USE)
================================ */
function changeRange(type, value) {
  const url = new URL(window.location.href);

  if (type === "day") url.searchParams.set("days", value);
  if (type === "week") url.searchParams.set("weeks", value);
  if (type === "month") url.searchParams.set("months", value);

  window.location.href = url.toString();
}
