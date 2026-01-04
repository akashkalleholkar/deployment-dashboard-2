function filterTable(tableId, searchValue) {
  const table = document.getElementById(tableId);
  const rows = table.getElementsByTagName("tr");
  searchValue = searchValue.toLowerCase();

  for (let i = 1; i < rows.length; i++) {
    const rowText = rows[i].innerText.toLowerCase();
    rows[i].style.display = rowText.includes(searchValue) ? "" : "none";
  }
}

function changeRange(type, value) {
  const url = new URL(window.location.href);

  if (type === "day") url.searchParams.set("days", value);
  if (type === "week") url.searchParams.set("weeks", value);
  if (type === "month") url.searchParams.set("months", value);

  window.location.href = url.toString();
}
