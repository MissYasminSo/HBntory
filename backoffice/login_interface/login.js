const form = document.getElementById('login-form');
const common_user_page = "../common_user_interface/common_user.html";
const admin_user_page = "../admin_user_interface/admin_user.html";

function parseData(event) {
    event.preventDefault()

    const formData = new FormData(form);
    const data = {};

    for (item of formData) {
        data[item[0]] = item[1];
    }

    console.log(data);

    if (data['username'] === 'Admin' && data['password'] === 'adminpassword') {
        console.log(window.location.href = admin_user_page);
    } else if (data['username'] === 'Common' && data['password'] === 'commonpassword') {
        console.log(window.location.href = common_user_page);
    } else {
        alert("Invalid username or password");
    }
}

form.addEventListener('submit', parseData);