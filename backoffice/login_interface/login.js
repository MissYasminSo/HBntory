const form = document.getElementById('login-form');

function parseData(event) {
    const formData = new FormData(form);
    const data = {};

    for (item of formData) {
        data[item[0]] = item[1];
    }

    console.log(data);
}

form.addEventListener('submit', parseData);