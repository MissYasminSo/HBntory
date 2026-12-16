const loginForm = document.getElementById('login-form');
const common_user_page = "common_user.html";
const admin_user_page = "admin_user.html";

// BASE API
const DATABASE_API_BASE_URL = "http://127.0.0.1:8000";

// No parameters required
const GET_ALL_BRANCHES = "/branches";
const GET_ALL_USERS = "/users";
const GET_ALL_STOCKS = "/stocks";
const LOGIN = "/auth/login";
const GET_ME = "/auth/me";

// Requires parameters
const GET_SINGLE_STOCK = "/stock";
const GET_ALL_BRANCH_STOCKS = "/stocks/branch";

// Roles
const ADMIN_ROLE = 1;
const COMMON_ROLE = 2;

// Status codes
const OK = 200;
const UNAUTHORIZED = 401;

async function parseData(event) {
  event.preventDefault();

  const getUsersResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ALL_USERS}`);
  const usersData = await getUsersResponse.json();

  const loginData = new FormData(loginForm);

  console.log(loginData.get('username'));
  const attemptedUsername = loginData.get('username');
  const attemptedPassword = loginData.get('password');
  const requestBody = JSON.stringify({
    'username': attemptedUsername,
    'password': attemptedPassword
  });

  const loginResponse = await fetch(`${DATABASE_API_BASE_URL}${LOGIN}`, {
    method: 'POST',
    credentials: 'include',
    headers: {
      'accept': '*/*',
      'Content-Type': 'application/json' 
    },
    body: requestBody
  });

  const statusCode = loginResponse.status;
  console.log(loginResponse.status);

  const getMeResponse = await fetch(`${DATABASE_API_BASE_URL}${GET_ME}`, {
    credentials: 'include'
  });
  const getMeData = await getMeResponse.json();
  console.log(getMeData);

  if (statusCode === OK) {
    window.location.href = getMeData['role_id'] === ADMIN_ROLE ? admin_user_page : common_user_page;
  } else if (statusCode === UNAUTHORIZED) {
    alert("Invalid username or password");
  } else {
    alert("Unknown Error");
  }
}

loginForm.addEventListener('submit', parseData);