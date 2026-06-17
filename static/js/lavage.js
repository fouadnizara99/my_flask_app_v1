document.getElementById("factureDate").innerText = new Date().toLocaleDateString();

let total = 0;
let services = [];

const PRODUITS_LAVAGE = {
    'SH-EXT-01': 'Champú carrocería',
    'CL-WHEEL': 'Limpiador de llantas',
    'CL-INT-01': 'Limpiador interior',
    'CL-GLASS': 'Limpiacristales',
    'MF-UNI': 'Paño microfibra',
    'WB-22': 'Escobilla 22"',
    'WB-20': 'Escobilla 20"',
    'WB-18': 'Escobilla 18"'
};

function createProduitSelectOptions() {
    return `
        <option value="">-- Seleccionar --</option>
        <optgroup label="🧼 PRODUCTOS LAVADO">
            <option value="SH-EXT-01">SH-EXT-01 - Champú carrocería</option>
            <option value="CL-WHEEL">CL-WHEEL - Limpiador de llantas</option>
            <option value="CL-INT-01">CL-INT-01 - Limpiador interior</option>
            <option value="CL-GLASS">CL-GLASS - Limpiacristales</option>
            <option value="MF-UNI">MF-UNI - Paño microfibra</option>
        </optgroup>
        <optgroup label="🌬️ ACCESORIOS">
            <option value="WB-22">WB-22 - Escobilla 22"</option>
            <option value="WB-20">WB-20 - Escobilla 20"</option>
            <option value="WB-18">WB-18 - Escobilla 18"</option>
        </optgroup>
        <option value="AUTRE">✏️ Otro (introducir manualmente)</option>
    `;
}

function onProduitSelectChange(selectElement) {
    const row = selectElement.closest('tr');
    const inputNom = row.querySelector('input[type="text"]');
    const value = selectElement.value;
    
    if (value === 'AUTRE') {
        inputNom.value = '';
        inputNom.readOnly = false;
        inputNom.focus();
    } else if (value && PRODUITS_LAVAGE[value]) {
        inputNom.value = value + ' - ' + PRODUITS_LAVAGE[value];
        inputNom.readOnly = true;
    } else {
        inputNom.value = '';
        inputNom.readOnly = false;
    }
    updateTotals();
}

function formatCurrency(x) {
    return parseFloat(x || 0).toFixed(2) + " €";
}

function addProduit(nom='', q=0, pu=0){
    const tbody = document.querySelector('#produitsTable tbody');
    const row = tbody.insertRow();
    row.innerHTML = `
        <td>
            <select onchange="onProduitSelectChange(this)" style="width:100%; padding:5px; margin-bottom:5px;">
                ${createProduitSelectOptions()}
            </select>
            <input type="text" value="${nom}" placeholder="Nombre producto" oninput="updateTotals()" style="width:100%;">
        </td>
        <td><input type="number" min="0" value="${q}" oninput="updateTotals()"></td>
        <td><input type="number" min="0" step="0.01" value="${pu}" oninput="updateTotals()"></td>
        <td>0 €</td>
        <td><button type="button" onclick="removeProduit(this)">❌</button></td>
    `;
    updateTotals();
}

function removeProduit(btn){
    const row = btn.parentNode.parentNode;
    row.parentNode.removeChild(row);
    updateTotals();
}

function selectService(name, price){
    services.push({name: name, price: price});
    total += price;
    
    const list = document.getElementById("selectedList");
    const li = document.createElement("li");
    li.innerHTML = `${name} - ${formatCurrency(price)} <button onclick="removeService(this, ${price})">❌</button>`;
    list.appendChild(li);
    
    updateTotals();
}

function removeService(btn, price){
    btn.parentElement.remove();
    total -= price;
    updateTotals();
}

function updateTotals(){
    let totalProduits = 0;
    
    const pRows = document.querySelectorAll('#produitsTable tbody tr');
    pRows.forEach(row => {
        const inputs = row.querySelectorAll('input[type="number"]');
        const q = parseFloat(inputs[0].value || 0);
        const pu = parseFloat(inputs[1].value || 0);
        const rowTotal = q * pu;
        row.cells[3].innerText = formatCurrency(rowTotal);
        totalProduits += rowTotal;
    });
    
    const baseHT = total + totalProduits;
    const tva = baseHT * 0.21;
    const ttc = baseHT + tva;
    
    document.getElementById("ht").innerText = formatCurrency(baseHT);
    document.getElementById("tva").innerText = formatCurrency(tva);
    document.getElementById("ttc").innerText = formatCurrency(ttc);
}

function saveInvoice(){
    const produits = [];
    const pRows = document.querySelectorAll('#produitsTable tbody tr');
    pRows.forEach(row => {
        const inputNom = row.querySelector('input[type="text"]');
        const inputs = row.querySelectorAll('input[type="number"]');
        produits.push({
            nom: inputNom.value,
            quantite: inputs[0].value,
            prix: inputs[1].value,
            total: row.cells[3].innerText
        });
    });
    
    function getVal(id) { const el = document.getElementById(id); return el ? el.value : ''; }

    const invoice = {
        client: getVal('client'),
        empresa: getVal('empresa'),
        nif: getVal('nif'),
        direccion: getVal('direccion'),
        codigo_postal: getVal('codigo_postal'),
        ciudad: getVal('ciudad'),
        telefono: getVal('telefono'),
        matricule: getVal('matricule'),
        date: document.getElementById('factureDate').innerText,
        forma_pago: getVal('forma_pago'),
        registro_mercantil: getVal('registro_mercantil'),
        iban: getVal('iban'),
        services: services,
        produits: produits,
        totals: {
            ht: document.getElementById('ht').innerText,
            tva: document.getElementById('tva').innerText,
            ttc: document.getElementById('ttc').innerText
        }
    };
    
    fetch('/prepare_facture', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(invoice)
    })
    .then(r => r.json())
    .then(res => {
        if(res.success) {
            if(res.token) sessionStorage.setItem('print_token', res.token);
            if(produits.length > 0) {
                fetch('/update_stock_vente', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        articles: produits,
                        service_type: 'Lavage',
                        client: invoice.client,
                        facture_numero: 'LAV-' + Date.now()
                    })
                }).catch(error => console.error(error));
            }
            window.location.href = '/preview_facture_lavage';
        }
    })
    .catch(error => { alert('Error al guardar'); console.error(error); });
}

function viewFacture(id) {
    window.location.href = '/view_facture/' + id + '?back=/lavage';
}
