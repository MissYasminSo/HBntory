// HTML Pages
const HOMEPAGE = "login.html"

// BASE API
const DATABASE_API_BASE_URL = "http://127.0.0.1:8000";
const HBNTORY_API_BASE_URL = "http://localhost:5001";

// No parameters required
const GET_ALL_BRANCHES = "/branches";
const CREATE_USER = "/user";
const GET_ALL_USERS = "/users";
const GET_ALL_STOCKS = "/stocks";
const GET_ALL_PRODUCTS = "/api/v1/products?limit=39";
const GET_ME = "/auth/me";
const LOGOUT_ALL = "/auth/logout-all";

// Requires parameters
const GET_SINGLE_USER = "/user";
const UPDATE_USER = "/user";
const GET_SINGLE_BRANCH = "/branch";
const GET_SINGLE_STOCK = "/stock";
const GET_ALL_BRANCH_STOCKS = "/stocks/branch";
const DELETE_USER = "/user";

// Status codes
const OK = 200;
const UNAUTHORIZED = 401;

// Document elements
const logoutButton = document.getElementById('logout-button');

const addUserButton = document.getElementById('add-user-button');

const userDetailsPage = document.getElementById('user-details');
const userUpdateForm = document.getElementById('user-update-form');
const userHeadingName = document.getElementById('user-heading-name');
const userHeadingID = document.getElementById('user-heading-id');
const usernameInput = document.getElementById('updated-username');
const passwordInput = document.getElementById('updated-password');
const branchInput = document.getElementById('updated-branch');
const cancelButton = document.getElementById('cancel-button');

const newUserDetailsPage = document.getElementById('new-user-details');
const newUserForm = document.getElementById('new-user-form');
const newBranchInput = document.getElementById('new-branch');
const newCancelButton = document.getElementById('new-cancel-button');

// Functions

async function checkLogin() {
  const getMeResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ME}`, {
    credentials: 'include'
  });
  const getMeData = await getMeResponse.json();
  console.log(getMeData);

  if (getMeData['role_id'] !== 1) {
    alert('401: Unauthorised');
    window.location.href = HOMEPAGE;
  }

}

async function logout() {
  const logoutResponse = await fetch(`${DATABASE_API_BASE_URL}${LOGOUT_ALL}`, {
    method: 'POST',
    credentials: 'include'
  })

  const statusCode = logoutResponse.status;
  console.log(logoutResponse.status);

  if (statusCode === OK) {
    window.location.href = HOMEPAGE;
  } else {
    alert("Unknown Error: Unable to logout");
  }

}

function displayUserDetails(userIdElement, userNameElement) {
  usernameInput.value = userNameElement.innerHTML;
  userDetailsPage.hidden = false;
  userHeadingName.innerHTML = userNameElement.innerHTML;
  userHeadingID.innerHTML = userIdElement.innerHTML;
}

async function deleteUser(userId, userName) {
  console.log(userId);
  if (confirm(`Are you sure you want to delete ${userName} (${userId})?`)) {
    await fetch(`${DATABASE_API_BASE_URL}${DELETE_USER}/${userId}`, {
      method: 'DELETE',
      credentials: 'include',
      headers: {
        'accept': '*/*'
      }
    });
    window.location.reload();
  }
}

async function addBranchOptions(selectElement) {
  const getBranchesResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ALL_BRANCHES}`);
  const branchesData = await getBranchesResponse.json();
  const commonBranchesData = branchesData.slice(1);

  console.log(commonBranchesData);
  
  for (let branch of commonBranchesData) {
    let optionElement = document.createElement('option');
    optionElement.value = branch['id'];
    optionElement.innerHTML = `${branch['id']}: ${branch['name']}`
    selectElement.appendChild(optionElement);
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
    addBranchOptions(branchInput);
    displayUserDetails(rowId, rowName);
  };

  const rowDelete = document.createElement('td');
  row.appendChild(rowDelete);
  const deleteButton = document.createElement('button');

  deleteButton.innerHTML = 'Delete';
  rowDelete.appendChild(deleteButton);
  deleteButton.onclick = function() {
    deleteUser(id, name);
  };
  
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
  console.log(userInfo['branch_id']);

  const updateData = new FormData(userUpdateForm);
  console.log(updateData);
  let updatedUsername;
  let updatedPassword = updateData.get('updated-password');
  let updatedBranch;
  
  if (updateData.get('updated-username') === "") {
    updatedUsername = userInfo['username'];
  } else {
    updatedUsername = updateData.get('updated-username');
  }
  
  if (updateData.get('updated-branch') === "") {
    updatedBranch = userInfo['branch_id'];
  } else {
    updatedBranch = updateData.get('updated-branch');
  }
  
  const requestBody = JSON.stringify({
    'username': updatedUsername,
    'role': 2,
    'branch_id': updatedBranch,
    'password': updatedPassword
  });

  console.log("Request Body:");
  console.log(requestBody);

  await fetch(`${DATABASE_API_BASE_URL}${UPDATE_USER}/${userID}`, {
  method: "PUT",
  credentials: 'include',
  headers: {
    "accept": "*/*",
    "Content-Type": "application/json"
  },
  body: requestBody,
  });

  window.location.reload();
}

async function addNewUser(event) {
  event.preventDefault();

  const newUserData = new FormData(newUserForm);
  console.log(newUserData);

  const newUsername = newUserData.get('new-username');
  const newPassword = newUserData.get('new-password');
  const newBranch = newUserData.get('new-branch');

  requestBody = JSON.stringify({
    'username': newUsername,
    'password': newPassword,
    'branch_id': newBranch,
    'role_id': 2
  })

  await fetch(`${DATABASE_API_BASE_URL}${CREATE_USER}`, {
  method: "POST",
  credentials: 'include',
  headers: {
    "accept": "*/*",
    "Content-Type": "application/json"
  },
  body: requestBody,
  });

  window.location.reload();
}

// DOM events

logoutButton.onclick = function() {
  logout();
}

cancelButton.onclick = function() {
  userDetailsPage.hidden = true;
}

addUserButton.onclick = function() {
  newUserDetailsPage.hidden = false;
  addBranchOptions(newBranchInput);
}

newCancelButton.onclick = function() {
  newUserDetailsPage.hidden = true;
}

userUpdateForm.addEventListener('submit', updateUserDetails);

newUserForm.addEventListener('submit', addNewUser);

// Main Code

retrieveUsers();
checkLogin();
