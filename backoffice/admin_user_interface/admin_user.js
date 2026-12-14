const commonUsers = [
  {
    "id": 2,
    "username":"Dzirare", 
    "branch_id":5,
    "password":"psswrd"
  },
  {
    "id": 3,
    "username":"Zdownie",
    "branch_id":2,
    "password":"PassWord"
  },
  {
    "id": 4,
    "username":"MissYasminSo",
    "branch_id":3,
    "password":"password"
  }
]

// Functions

function getRndInteger(min, max) {
  return Math.floor(Math.random() * (max - min + 1) ) + min;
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
    const button = document.createElement('button');

    button.innerHTML = 'Edit';
    rowEdit.appendChild(button);

    const rowPlaceholder = document.createElement('td');
    row.appendChild(rowPlaceholder);
    
    return row;
}

// Main Code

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