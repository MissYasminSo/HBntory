// BASE API
const DATABASE_API_BASE_URL = "http://127.0.0.1:8000";
const HBNTORY_API_BASE_URL = "http://localhost:5001";

// No parameters required
const GET_ALL_BRANCHES = "/branches";
const GET_ALL_USERS = "/users";
const GET_ALL_STOCKS = "/stocks";
const GET_ALL_PRODUCTS = "/api/v1/products?limit=39";

// Requires parameters
const GET_SINGLE_USER = "/user";
const GET_SINGLE_BRANCH = "/branch";
const GET_SINGLE_STOCK = "/stock";
const GET_ALL_BRANCH_STOCKS = "/stocks/branch";

// Functions

function populateTableRow(row, id, name, branch_id) {

  const rowId = document.createElement('td');
  rowId.innerHTML = id;
  row.appendChild(rowId);

  const rowName = document.createElement('td');
  rowName.innerHTML = name;
  row.appendChild(rowName);

  const rowBranch = document.createElement('td');
  rowBranch.innerHTML = branch_id;
  row.appendChild(rowBranch);

  const rowEdit = document.createElement('td');
  row.appendChild(rowEdit);
  const button = document.createElement('button');

  button.innerHTML = 'Edit';
  rowEdit.appendChild(button);

  const rowPlaceholder = document.createElement('td');
  row.appendChild(rowPlaceholder);
  
  return row;
}

async function retrieveUsers() {
  const getUsersResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ALL_USERS}`);
  const usersData = await getUsersResponse.json();

  console.log("Users Data:");
  console.log(usersData.slice(1));

  const commonUsers = usersData.slice(1);

  const tableBody = document.querySelector('tbody');

  i = 0;
  for (let user of commonUsers) {
    let tableRow = document.createElement('tr');
    tableRow = populateTableRow(tableRow, user['id'], user['username'], user['branch_id']);
    if (i % 2 === 0) {
      tableRow.classList.add('coloured');
    } else {
      tableRow.classList.add('non-coloured');
    }
    tableBody.appendChild(tableRow);
    i++;
  }
}

// Main Code

retrieveUsers();
