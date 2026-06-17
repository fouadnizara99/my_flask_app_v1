document.getElementById("factureDate").innerText = new Date().toLocaleDateString();

const REFERENCES_ARTICLES = {
    'OF-UNIV-01': 'Filtro de aceite universal',
    'AF-UNIV-01': 'Filtro de aire universal',
    'FF-UNIV-01': 'Filtro de combustible (gasolina)',
    'DF-UNIV-01': 'Filtro de combustible (diésel)',
    'CF-UNIV-01': 'Filtro de habitáculo (polen)',
    'SP-BKR-01': 'Bujía encendido (NGK / Bosch estándar)',
    'GL-DSL-01': 'Bujía de precalentamiento diésel',
    'BAT-60AH': 'Batería 60Ah',
    'BAT-70AH': 'Batería 70Ah',
    'BP-FR-A01': 'Pastillas de freno delanteras (universales)',
    'BP-RR-A01': 'Pastillas de freno traseras',
    'BD-FR-01': 'Disco de freno delantero',
    'BF-DOT4': 'Líquido de frenos DOT 4',
    'BELT-6PK': 'Correa de accesorios 6PK',
    'BELT-5PK': 'Correa de accesorios 5PK',
    'TB-KIT-01': 'Kit de distribución (modelos comunes)',
    'OIL-5W30': 'Aceite motor 5W30',
    'OIL-10W40': 'Aceite motor 10W40',
    'OIL-15W40': 'Aceite motor 15W40',
    'COOL-G12': 'Refrigerante G12',
    'ATF-UNI': 'Aceite transmisión automática',
    'GB-OIL-75W90': 'Aceite caja de cambios 75W90',
    'WB-22': 'Escobilla limpiaparabrisas 22"',
    'WB-20': 'Escobilla limpiaparabrisas 20"',
    'WB-18': 'Escobilla limpiaparabrisas 18"',
    'BL-H7': 'Bombilla H7',
    'BL-H4': 'Bombilla H4',
    'CL-BRAKE': 'Limpiador de frenos',
    'WD-UNI': 'Lubricante multiuso',
    'SEAL-RTV': 'Sellador motor RTV',
    'DEG-ENG': 'Desengrasante motor',
    'SH-EXT-01': 'Champú carrocería',
    'CL-WHEEL': 'Limpiador de llantas',
    'CL-INT-01': 'Limpiador interior',
    'CL-GLASS': 'Limpiacristales',
    'MF-UNI': 'Paño microfibra'
};

function createSelectOptions() {
    return `
        <option value="">-- Seleccionar --</option>
        <optgroup label="🛢️ FILTROS">
            <option value="OF-UNIV-01">OF-UNIV-01 - Filtro de aceite universal</option>
            <option value="AF-UNIV-01">AF-UNIV-01 - Filtro de aire universal</option>
            <option value="FF-UNIV-01">FF-UNIV-01 - Filtro de combustible (gasolina)</option>
            <option value="DF-UNIV-01">DF-UNIV-01 - Filtro de combustible (diésel)</option>
            <option value="CF-UNIV-01">CF-UNIV-01 - Filtro de habitáculo (polen)</option>
        </optgroup>
        <optgroup label="🔥 ENCENDIDO / ARRANQUE">
            <option value="SP-BKR-01">SP-BKR-01 - Bujía encendido</option>
            <option value="GL-DSL-01">GL-DSL-01 - Bujía de precalentamiento diésel</option>
            <option value="BAT-60AH">BAT-60AH - Batería 60Ah</option>
            <option value="BAT-70AH">BAT-70AH - Batería 70Ah</option>
        </optgroup>
        <optgroup label="🛑 FRENADO">
            <option value="BP-FR-A01">BP-FR-A01 - Pastillas freno delanteras</option>
            <option value="BP-RR-A01">BP-RR-A01 - Pastillas freno traseras</option>
            <option value="BD-FR-01">BD-FR-01 - Disco freno delantero</option>
            <option value="BF-DOT4">BF-DOT4 - Líquido frenos DOT 4</option>
        </optgroup>
        <optgroup label="⚙️ TRANSMISIÓN">
            <option value="BELT-6PK">BELT-6PK - Correa 6PK</option>
            <option value="BELT-5PK">BELT-5PK - Correa 5PK</option>
            <option value="TB-KIT-01">TB-KIT-01 - Kit distribución</option>
        </optgroup>
        <optgroup label="🌡️ FLUIDOS Y ACEITES">
            <option value="OIL-5W30">OIL-5W30 - Aceite 5W30</option>
            <option value="OIL-10W40">OIL-10W40 - Aceite 10W40</option>
            <option value="OIL-15W40">OIL-15W40 - Aceite 15W40</option>
            <option value="COOL-G12">COOL-G12 - Refrigerante G12</option>
            <option value="ATF-UNI">ATF-UNI - Aceite transmisión</option>
            <option value="GB-OIL-75W90">GB-OIL-75W90 - Aceite caja 75W90</option>
        </optgroup>
        <optgroup label="🌬️ VISIBILIDAD">
            <option value="WB-22">WB-22 - Escobilla 22"</option>
            <option value="WB-20">WB-20 - Escobilla 20"</option>
            <option value="WB-18">WB-18 - Escobilla 18"</option>
            <option value="BL-H7">BL-H7 - Bombilla H7</option>
            <option value="BL-H4">BL-H4 - Bombilla H4</option>
        </optgroup>
        <optgroup label="🧪 PRODUCTOS TALLER">
            <option value="CL-BRAKE">CL-BRAKE - Limpiador frenos</option>
            <option value="WD-UNI">WD-UNI - Lubricante multiuso</option>
            <option value="SEAL-RTV">SEAL-RTV - Sellador RTV</option>
            <option value="DEG-ENG">DEG-ENG - Desengrasante</option>
        </optgroup>
        <optgroup label="🧼 LAVAGE AUTO">
            <option value="SH-EXT-01">SH-EXT-01 - Champú carrocería</option>
            <option value="CL-WHEEL">CL-WHEEL - Limpiador llantas</option>
            <option value="CL-INT-01">CL-INT-01 - Limpiador interior</option>
            <option value="CL-GLASS">CL-GLASS - Limpiacristales</option>
            <option value="MF-UNI">MF-UNI - Paño microfibra</option>
        </optgroup>
        <option value="AUTRE">✏️ Otro (introducir manualmente)</option>
    `;
}

function onArticleSelectChange(selectElement) {
    const row = selectElement.closest('tr');
    const inputNom = row.querySelector('input[type="text"]');
    const value = selectElement.value;
    
    if (value === 'AUTRE') {
        inputNom.value = '';
        inputNom.readOnly = false;
        inputNom.focus();
    } else if (value && REFERENCES_ARTICLES[value]) {
        inputNom.value = value + ' - ' + REFERENCES_ARTICLES[value];
        inputNom.readOnly = true;
    } else {
        inputNom.value = '';
        inputNom.readOnly = false;
    }
    updateTotals();
}

function ouvrirGestionStock() {
    window.location.href = '/gestion_stock';
}

function formatCurrency(x) {
    return parseFloat(x || 0).toFixed(2) + " €";
}

function addArticle(nom='', q=0, pu=0){
    const tbody = document.querySelector('#articlesTable tbody');
    const row = tbody.insertRow();
    row.innerHTML = `
        <td>
            <select onchange="onArticleSelectChange(this)" style="width:100%; padding:5px; margin-bottom:5px;">
                ${createSelectOptions()}
            </select>
            <input type="text" value="${nom}" placeholder="Nombre artículo" oninput="updateTotals()" style="width:100%;">
        </td>
        <td><input type="number" min="0" value="${q}" oninput="updateTotals()"></td>
        <td><input type="number" min="0" step="0.01" value="${pu}" oninput="updateTotals()"></td>
        <td>0 €</td>
        <td><button type="button" onclick="removeRow(this)">❌</button></td>
    `;
    updateTotals();
}

function removeRow(btn){
    const row = btn.parentNode.parentNode;
    row.parentNode.removeChild(row);
    updateTotals();
}

function updateTotals(){
    let sousTotal = 0;
    const rows = document.querySelectorAll('#articlesTable tbody tr');
    
    rows.forEach(row => {
        const inputs = row.querySelectorAll('input[type="number"]');
        const q = parseFloat(inputs[0].value || 0);
        const pu = parseFloat(inputs[1].value || 0);
        const total = q * pu;
        row.cells[3].innerText = formatCurrency(total);
        sousTotal += total;
    });
    
    const tva = sousTotal * 0.21;
    const totalTTC = sousTotal + tva;
    
    document.getElementById('sousTotal').innerText = formatCurrency(sousTotal);
    document.getElementById('tva').innerText = formatCurrency(tva);
    document.getElementById('totalTTC').innerText = formatCurrency(totalTTC);
}

function saveInvoice(){
    updateTotals();
    
    function getVal(id) { const el = document.getElementById(id); return el ? el.value : ''; }

    const invoice = {
        client: getVal('client'),
        empresa: getVal('empresa'),
        nif: getVal('nif'),
        direccion: getVal('direccion'),
        codigo_postal: getVal('codigo_postal'),
        ciudad: getVal('ciudad'),
        telefono: getVal('telefono'),
        reference: getVal('reference'),
        date: document.getElementById('factureDate').innerText,
        forma_pago: getVal('forma_pago'),
        registro_mercantil: getVal('registro_mercantil'),
        iban: getVal('iban'),
        articles: [],
        totals: {
            sousTotal: document.getElementById('sousTotal').innerText,
            tva: document.getElementById('tva').innerText,
            totalTTC: document.getElementById('totalTTC').innerText
        }
    };
    
    const rows = document.querySelectorAll('#articlesTable tbody tr');
    rows.forEach(row => {
        const inputNom = row.querySelector('input[type="text"]');
        const inputs = row.querySelectorAll('input[type="number"]');
        invoice.articles.push({
            nom: inputNom.value,
            quantite: inputs[0].value,
            prix: inputs[1].value,
            total: row.cells[3].innerText
        });
    });
    
    fetch('/prepare_facture', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(invoice)
    })
    .then(r => r.json())
    .then(res => {
        if(res.success) {
            if(res.token) sessionStorage.setItem('print_token', res.token);
            fetch('/update_stock_vente', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    articles: invoice.articles,
                    service_type: 'Magasin',
                    client: invoice.client,
                    facture_numero: 'M-' + Date.now()
                })
            }).catch(error => console.error(error));
            window.location.href = '/preview_facture_magasin';
        }
    })
    .catch(error => { alert('Error al guardar'); console.error(error); });
}

function viewFacture(id) {
    window.location.href = '/view_facture/' + id + '?back=/magasin';
}
