const form = document.getElementById('login-form');
const common_user_page = "../common_user_interface/common_user.html";
const admin_user_page = "../admin_user_interface/admin_user.html";

// BASE API
const API_BASE_URL = "http://127.0.0.1:8000"

// No parameters required
const GET_ALL_BRANCHES = "/branches"
const GET_ALL_USERS = "/users"
const GET_ALL_STOCKS = "/stocks"

// Requires parameters
const GET_SINGLE_STOCK = "/stock"
const GET_ALL_BRANCH_STOCKS = "/stocks/branch"

async function parseData(event) {
    event.preventDefault()

    const formData = new FormData(form);
    const data = {};

    for (item of formData) {
        data[item[0]] = item[1];
    }

    console.log(data);

    const usersResponse = await fetch(`${API_BASE_URL}${GET_ALL_USERS}`);
    const users = await usersResponse.json();

    console.log(users);

    if (data['username'] === '1' && data['password'] === 'adminpassword') {
        console.log(window.location.href = admin_user_page);
    }

    for (let user of users) {
        if (Number(data['username']) === 1) {
            continue;
        } else if (user['id'] === Number(data['username']) && data['password'] === 'commonpassword') {
            console.log(window.location.href = `${common_user_page}?id=${user['id']}`);
        }
    }

    alert("Invalid username or password");
}

form.addEventListener('submit', parseData);