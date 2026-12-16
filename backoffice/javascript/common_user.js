//HTML Pages
HOMEPAGE = 'login.html';

// BASE API
const DATABASE_API_BASE_URL = "http://127.0.0.1:8000";
const HBNTORY_API_BASE_URL = "http://localhost:5001";

// API paths - No parameters required
const GET_ALL_BRANCHES = "/branches";
const GET_ALL_USERS = "/users";
const GET_ALL_STOCKS = "/stocks";
const GET_ALL_PRODUCTS = "/api/v1/products?limit=39";
const GET_ME = "/auth/me";
const LOGOUT_ALL = "/auth/logout-all";

// API paths - Requires parameters
const GET_SINGLE_USER = "/user";
const GET_SINGLE_BRANCH = "/branch";
const GET_SINGLE_STOCK = "/stock";
const GET_ALL_BRANCH_STOCKS = "/stocks/branch";
const UPDATE_STOCK = "/stock";

// Status codes
const OK = 200;

// Document elements
const logoutButton = document.getElementById('logout-button');

const productUpdateForm = document.getElementById('product-update-form');
const productDetailsPage = document.getElementById('product-details');
const productHeadingName = document.getElementById('product-heading-name');
const productHeadingID = document.getElementById('product-heading-id');
const stockInput = document.getElementById('stock-input');
const addStockButton = document.getElementById('add-stock');
const subtractStockButton = document.getElementById('subtract-stock');
const cancelButton = document.getElementById('cancel-button');

// Functions

async function checkLogin() {
  const getMeResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ME}`, {
    credentials: 'include'
  });

  if (getMeResponse.status !== OK) {
    alert("401: Unauthorised");
    window.location.href = HOMEPAGE;
  }

  const getMeData = await getMeResponse.json();
  console.log(getMeData);
  return getMeData;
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

function displayProductDetails(productIdElement, productNameElement) {
  stockInput.value = 0;
  productDetailsPage.hidden = false;
  productHeadingName.innerHTML = productNameElement.innerHTML;
  productHeadingID.innerHTML = productIdElement.innerHTML;
}

function populateTableRow(row, id, name, quantity) {

  const rowId = document.createElement('td');
  rowId.innerHTML = id;
  row.appendChild(rowId);

  const rowName = document.createElement('td');
  rowName.innerHTML = name;
  row.appendChild(rowName);

  const rowQuantity = document.createElement('td');
  rowQuantity.innerHTML = quantity;
  row.appendChild(rowQuantity);

  const rowEdit = document.createElement('td');
  row.appendChild(rowEdit);
  const button = document.createElement('button');

  button.classList.add('edit-buttons');
  button.innerHTML = 'Edit';
  rowEdit.appendChild(button);
  button.onclick = function() {
    displayProductDetails(rowId, rowName);
  };

  const rowPlaceholder = document.createElement('td');
  row.appendChild(rowPlaceholder);
  
  return row;
}

async function retrieveProducts() {
  const getAllProductsResponse = await fetch(`${HBNTORY_API_BASE_URL}${GET_ALL_PRODUCTS}`);
  const productData = await getAllProductsResponse.json();

  return productData;
}

async function displayUserBranch(userID) {
  const getSingleUserResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_SINGLE_USER}/${userID}`);
  const userData = await getSingleUserResponse.json();

  const branchID = userData['branch_id'];

  const getSingleBranchResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_SINGLE_BRANCH}/${branchID}`);
  const branchData = await getSingleBranchResponse.json();
  
  let branchName = branchData['name'];
  branchName = branchName.split(" ");
  for (let i = 0; i < branchName.length; i++) {
    branchName[i] = branchName[i].charAt(0).toUpperCase() + branchName[i].slice(1);
  }
  branchName = branchName.join(" ");

  branchNameElement = document.getElementById('branch-name');
  branchNameElement.textContent = `Branch: ${branchName} (${branchID})`;

  console.log(branchID);
  return branchID;
}

async function displayUserName(userID) {
  const getSingleUserResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_SINGLE_USER}/${userID}`);
  const userData = await getSingleUserResponse.json();

  console.log(userData);

  const username = userData['username'];
  console.log(username);

  usernameElement = document.getElementById('username');
  usernameElement.textContent = `User: ${username} (${userID})`;
}

async function displayBranchStock(userID) {
  // Retrieve user's branch ID
  const getSingleUserResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_SINGLE_USER}/${userID}`);
  const userData = await getSingleUserResponse.json();

  const branchID = userData['branch_id'];

  // Retrieve the branch's current stock details
  const getBranchStockResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ALL_BRANCH_STOCKS}/${branchID}`);
  const branchStockData = await getBranchStockResponse.json();

  // Retrieve all available products and associate their IDs with their names
  const productData = await retrieveProducts();

  const productObjects = {};

  for (let product of productData['results']) {
    productObjects[product['id']] = product['name'];
  }

  // Display all stock within user's branch
  const tableBody = document.querySelector('tbody');
  let add_coloured = true;
  console.log('Branch Stock Data:');
  console.log(branchStockData);
  const sortedBranchStockData = branchStockData.sort((a, b) => a['product_id'] - b['product_id']);
  for (let stock of branchStockData) {
    let tableRow = document.createElement('tr');
    tableRow = populateTableRow(tableRow, stock['product_id'], productObjects[stock['product_id']], stock['quantity']);
    
    add_coloured ? tableRow.classList.add('coloured') : tableRow.classList.add('non-coloured');
    add_coloured = !add_coloured;
    
    tableBody.appendChild(tableRow);
  }
}

async function updateProductQuantity(event) {
  event.preventDefault();

  const updateData = new FormData(productUpdateForm);
  let updateQuantity = Number(updateData.get('update-quantity'));

  const userData = await checkLogin();

  const branchID = userData['branch_id'];

  // Retrieve the branch's current stock details
  const getBranchStockResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ALL_BRANCH_STOCKS}/${branchID}`);
  const branchStockData = await getBranchStockResponse.json();
  let currentStock;

  for (let stockInfo of branchStockData) {
    if (stockInfo['product_id'] === Number(productHeadingID.innerHTML)){
      console.log("Stock to update");
      console.log(stockInfo);
      currentStock = stockInfo;
      break;
    }
  }

  updateQuantity = currentStock['quantity'] + updateQuantity;
  console.log("New Stock Quantity");
  console.log(updateQuantity);

  const requestBody = JSON.stringify({ 'quantity': Number(updateQuantity) });

  await fetch(`${DATABASE_API_BASE_URL}${UPDATE_STOCK}/${currentStock['id']}`, {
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

async function displayPageInfo() {
  const userData = await checkLogin();
  console.log("USER DATA");
  console.log(userData);
  console.log("---------------");

  displayUserBranch(userData['id']);
  displayUserName(userData['id']);
  displayBranchStock(userData['id']);
}

// DOM Events

logoutButton.onclick = function() {
  logout();
}

addStockButton.onclick = function() {
  stockInput.value = Number(stockInput.value) + 1;
}

subtractStockButton.onclick = function() {
  stockInput.value = Number(stockInput.value) - 1;
}

cancelButton.onclick = function() {
  productDetailsPage.hidden = true;
}

productUpdateForm.addEventListener('submit', updateProductQuantity);

// Main Code

displayPageInfo();
checkLogin();