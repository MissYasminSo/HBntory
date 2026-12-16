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
const UPDATE_USER = "/user";
const GET_SINGLE_BRANCH = "/branch";
const GET_SINGLE_STOCK = "/stock";
const GET_ALL_BRANCH_STOCKS = "/stocks/branch";

// Document elements
const userDetailsPage = document.getElementById('user-details');
const userUpdateForm = document.getElementById('user-update-form');
const userHeadingName = document.getElementById('user-heading-name');
const userHeadingID = document.getElementById('user-heading-id');
const usernameInput = document.getElementById('username-input');
const passwordInput = document.getElementById('password-input');
const branchInput = document.getElementById('branch-input');
const cancelButton = document.getElementById('cancel-button');

// Functions

function displayUserDetails(userIdElement, userNameElement) {
  usernameInput.value = userNameElement.innerHTML;
  userDetailsPage.hidden = false;
  userHeadingName.innerHTML = userNameElement.innerHTML;
  userHeadingID.innerHTML = userIdElement.innerHTML;
}

async function addBranchOptions() {
  const getBranchesResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ALL_BRANCHES}`);
  const branchesData = await getBranchesResponse.json();
  const commonBranchesData = branchesData.slice(1);

  console.log(commonBranchesData);
  
  for (let branch of commonBranchesData) {
    let optionElement = document.createElement('option');
    optionElement.value = branch['id'];
    optionElement.innerHTML = `${branch['id']}: ${branch['name']}`
    branchInput.appendChild(optionElement);
  }
}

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
  const editButton = document.createElement('button');

  editButton.innerHTML = 'Edit';
  rowEdit.appendChild(editButton);
  editButton.onclick = function() {
    addBranchOptions();
    displayUserDetails(rowId, rowName);
  };

  const rowDelete = document.createElement('td');
  row.appendChild(rowDelete);
  const deleteButton = document.createElement('button');

  deleteButton.innerHTML = 'Delete';
  rowDelete.appendChild(deleteButton);
  
  return row;
}

async function retrieveUsers() {
  const getUsersResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ALL_USERS}`);
  const usersData = await getUsersResponse.json();

  console.log("Users Data:");
  console.log(usersData.slice(1));

  const commonUsers = usersData.slice(1);
  const sortedCommonUsers = commonUsers.sort((a, b) => a['id'] - b['id']);

  const tableBody = document.querySelector('tbody');

  i = 0;
  for (let user of sortedCommonUsers) {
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


async function updateUserDetails(event) {
  event.preventDefault();
  const userID = Number(userHeadingID.innerHTML);

  const userInfoResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_SINGLE_USER}/${userID}`);
  const userInfo = await userInfoResponse.json();
  console.log("User's Branch:");
  console.log(userInfo);
  console.log(userInfo[0]['branch_id']);

  const updateData = new FormData(userUpdateForm);
  console.log(updateData);
  let updateQuantity = Number(updateData.get('update-quantity'));
  let newUsername;
  let newPassword = updateData.get('new-password');
  let newBranch;
  
  if (updateData.get('new-username') === "") {
    newUsername = userInfo[0]['username'];
  } else {
    newUsername = updateData.get('new-username');
  }
  
  if (updateData.get('new-branch') === "") {
    newBranch = userInfo[0]['branch_id'];
  } else {
    newBranch = updateData.get('new-branch');
  }
  
  const requestBody = JSON.stringify({
    'username': newUsername,
    'role': 1,
    'branch_id': newBranch,
    'password': 'newpassword'
  });

  console.log("Request Body:");
  console.log(requestBody);

  await fetch(`${DATABASE_API_BASE_URL}${UPDATE_USER}/${userID}`, {
  method: "PUT",
  headers: {
    "accept": "*/*",
    "Content-Type": "application/json"
  },
  body: requestBody,
  });

  window.location.reload();
}

// DOM events

cancelButton.onclick = function() {
  userDetailsPage.hidden = true;
}

userUpdateForm.addEventListener('submit', updateUserDetails);

// Main Code

retrieveUsers();
