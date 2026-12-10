const branches = ["Springvale", "Sydenham", "Bundoora", "Keilor Plains", "Yarraville"]
const randomIndex = Math.floor(Math.random() * branches.length);
const randomBranch = branches[randomIndex];
const products = [
    {
      "id": 1,
      "sku": "HB-LAP-1001",
      "name": "Holberton Student Laptop 14",
      "description": "Training catalog item for HBntory integration: holberton student laptop 14.",
      "category": "Laptops",
      "brand": "Holberton",
      "supplier_id": "SUP-HBT-001",
      "supplier_name": "Holberton Tools Co.",
      "unit_price": 799.0,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 1.35,
      "tags": [
        "student",
        "portable",
        "linux-ready"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 2,
      "sku": "HB-LAP-1002",
      "name": "Holberton Student Laptop 16",
      "description": "Training catalog item for HBntory integration: holberton student laptop 16.",
      "category": "Laptops",
      "brand": "Holberton",
      "supplier_id": "SUP-HBT-001",
      "supplier_name": "Holberton Tools Co.",
      "unit_price": 999.0,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 1.82,
      "tags": [
        "student",
        "performance",
        "linux-ready"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 3,
      "sku": "HB-MON-2101",
      "name": "27 inch Lab Monitor",
      "description": "Training catalog item for HBntory integration: 27 inch lab monitor.",
      "category": "Displays",
      "brand": "LabForge",
      "supplier_id": "SUP-LAB-002",
      "supplier_name": "LabForge Supplies",
      "unit_price": 229.5,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 5.1,
      "tags": [
        "display",
        "lab",
        "hdmi"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 4,
      "sku": "HB-MON-2102",
      "name": "24 inch Compact Monitor",
      "description": "Training catalog item for HBntory integration: 24 inch compact monitor.",
      "category": "Displays",
      "brand": "LabForge",
      "supplier_id": "SUP-LAB-002",
      "supplier_name": "LabForge Supplies",
      "unit_price": 169.99,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 3.9,
      "tags": [
        "display",
        "compact",
        "vga"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 5,
      "sku": "HB-DCK-3001",
      "name": "USB-C Teaching Dock",
      "description": "Training catalog item for HBntory integration: usb-c teaching dock.",
      "category": "Accessories",
      "brand": "WebCraft",
      "supplier_id": "SUP-WEB-004",
      "supplier_name": "WebCraft Devices",
      "unit_price": 89.9,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.42,
      "tags": [
        "usb-c",
        "dock",
        "classroom"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 6,
      "sku": "HB-KBD-4101",
      "name": "Mechanical Keyboard EN",
      "description": "Training catalog item for HBntory integration: mechanical keyboard en.",
      "category": "Accessories",
      "brand": "Campus",
      "supplier_id": "SUP-CMP-003",
      "supplier_name": "Campus Components",
      "unit_price": 74.0,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.91,
      "tags": [
        "keyboard",
        "mechanical",
        "english"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 7,
      "sku": "HB-KBD-4102",
      "name": "Compact Keyboard ES",
      "description": "Training catalog item for HBntory integration: compact keyboard es.",
      "category": "Accessories",
      "brand": "Campus",
      "supplier_id": "SUP-CMP-003",
      "supplier_name": "Campus Components",
      "unit_price": 49.99,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.65,
      "tags": [
        "keyboard",
        "spanish",
        "compact"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 8,
      "sku": "HB-MSE-4201",
      "name": "Wireless Mouse",
      "description": "Training catalog item for HBntory integration: wireless mouse.",
      "category": "Accessories",
      "brand": "Campus",
      "supplier_id": "SUP-CMP-003",
      "supplier_name": "Campus Components",
      "unit_price": 24.99,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.11,
      "tags": [
        "mouse",
        "wireless",
        "office"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 9,
      "sku": "HB-CAM-5101",
      "name": "HD Webcam",
      "description": "Training catalog item for HBntory integration: hd webcam.",
      "category": "Video",
      "brand": "WebCraft",
      "supplier_id": "SUP-WEB-004",
      "supplier_name": "WebCraft Devices",
      "unit_price": 59.5,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.18,
      "tags": [
        "webcam",
        "remote",
        "video"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 10,
      "sku": "HB-MIC-5201",
      "name": "USB Classroom Microphone",
      "description": "Training catalog item for HBntory integration: usb classroom microphone.",
      "category": "Audio",
      "brand": "WebCraft",
      "supplier_id": "SUP-WEB-004",
      "supplier_name": "WebCraft Devices",
      "unit_price": 64.9,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.31,
      "tags": [
        "microphone",
        "usb",
        "classroom"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 11,
      "sku": "HB-HDS-5301",
      "name": "Noise-Isolating Headset",
      "description": "Training catalog item for HBntory integration: noise-isolating headset.",
      "category": "Audio",
      "brand": "LabForge",
      "supplier_id": "SUP-LAB-002",
      "supplier_name": "LabForge Supplies",
      "unit_price": 39.9,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.29,
      "tags": [
        "headset",
        "audio",
        "support"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 12,
      "sku": "HB-RTR-6101",
      "name": "Lab Router AC1200",
      "description": "Training catalog item for HBntory integration: lab router ac1200.",
      "category": "Networking",
      "brand": "OpsReady",
      "supplier_id": "SUP-OPS-005",
      "supplier_name": "OpsReady Warehouse",
      "unit_price": 119.0,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.72,
      "tags": [
        "network",
        "router",
        "wifi"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 13,
      "sku": "HB-SWT-6201",
      "name": "8-Port Managed Switch",
      "description": "Training catalog item for HBntory integration: 8-port managed switch.",
      "category": "Networking",
      "brand": "OpsReady",
      "supplier_id": "SUP-OPS-005",
      "supplier_name": "OpsReady Warehouse",
      "unit_price": 89.0,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.58,
      "tags": [
        "network",
        "switch",
        "managed"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 14,
      "sku": "HB-CBL-6301",
      "name": "Ethernet Cable 2m",
      "description": "Training catalog item for HBntory integration: ethernet cable 2m.",
      "category": "Networking",
      "brand": "OpsReady",
      "supplier_id": "SUP-OPS-005",
      "supplier_name": "OpsReady Warehouse",
      "unit_price": 5.99,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.05,
      "tags": [
        "cable",
        "ethernet",
        "cat6"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 15,
      "sku": "HB-SSD-7101",
      "name": "External SSD 1TB",
      "description": "Training catalog item for HBntory integration: external ssd 1tb.",
      "category": "Storage",
      "brand": "LabForge",
      "supplier_id": "SUP-LAB-002",
      "supplier_name": "LabForge Supplies",
      "unit_price": 99.99,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.09,
      "tags": [
        "storage",
        "ssd",
        "backup"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 16,
      "sku": "HB-SSD-7102",
      "name": "External SSD 2TB",
      "description": "Training catalog item for HBntory integration: external ssd 2tb.",
      "category": "Storage",
      "brand": "LabForge",
      "supplier_id": "SUP-LAB-002",
      "supplier_name": "LabForge Supplies",
      "unit_price": 159.99,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.12,
      "tags": [
        "storage",
        "ssd",
        "backup"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 17,
      "sku": "HB-USB-7201",
      "name": "USB Drive 64GB",
      "description": "Training catalog item for HBntory integration: usb drive 64gb.",
      "category": "Storage",
      "brand": "Campus",
      "supplier_id": "SUP-CMP-003",
      "supplier_name": "Campus Components",
      "unit_price": 8.99,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.02,
      "tags": [
        "storage",
        "usb",
        "portable"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 18,
      "sku": "HB-USB-7202",
      "name": "USB Drive 128GB",
      "description": "Training catalog item for HBntory integration: usb drive 128gb.",
      "category": "Storage",
      "brand": "Campus",
      "supplier_id": "SUP-CMP-003",
      "supplier_name": "Campus Components",
      "unit_price": 14.99,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.02,
      "tags": [
        "storage",
        "usb",
        "portable"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 19,
      "sku": "HB-PWR-8101",
      "name": "Laptop Charger 65W",
      "description": "Training catalog item for HBntory integration: laptop charger 65w.",
      "category": "Power",
      "brand": "Holberton",
      "supplier_id": "SUP-HBT-001",
      "supplier_name": "Holberton Tools Co.",
      "unit_price": 34.5,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.24,
      "tags": [
        "charger",
        "power",
        "laptop"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    },
    {
      "id": 20,
      "sku": "HB-PWR-8102",
      "name": "USB-C Charger 100W",
      "description": "Training catalog item for HBntory integration: usb-c charger 100w.",
      "category": "Power",
      "brand": "Holberton",
      "supplier_id": "SUP-HBT-001",
      "supplier_name": "Holberton Tools Co.",
      "unit_price": 59.0,
      "currency": "USD",
      "discontinued": false,
      "weight_kg": 0.31,
      "tags": [
        "charger",
        "usb-c",
        "fast-charge"
      ],
      "updated_at": "2026-05-22T12:00:00Z"
    }
]

// Functions

function getRndInteger(min, max) {
  return Math.floor(Math.random() * (max - min + 1) ) + min;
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

    button.innerHTML = 'Edit';
    rowEdit.appendChild(button);

    const rowPlaceholder = document.createElement('td');
    row.appendChild(rowPlaceholder);
    
    return row;
}

// Main Code

branchNameElement = document.getElementById('branch-name');
branchNameElement.textContent = `${randomBranch} Branch`;

const tableBody = document.querySelector('tbody');

i = 0;
for (let product of products) {
    let tableRow = document.createElement('tr');
    tableRow = populateTableRow(tableRow, product['id'], product['name'], getRndInteger(0, 20));
    if (i % 2 === 0) {
        tableRow.classList.add('coloured');
    } else {
        tableRow.classList.add('non-coloured');
    }
    tableBody.appendChild(tableRow);
    i++;
}