<script>
let db = JSON.parse(localStorage.getItem("facturesDB")) || [];

function saveFacture(){
  let f = {
    id: numero.value,
    date: date.value,
    service: service.value,
    montant: montant.value,
    statut: "No enviada"
  };

  if(!f.id || !f.date || !f.montant){
    alert("Campos faltantes");
    return;
  }

  db.push(f);
  localStorage.setItem("facturesDB", JSON.stringify(db));
  afficherDB();
}

function afficherDB(){
  let t = document.getElementById("db");
  t.innerHTML = "";

  db.forEach((f,i)=>{
    t.innerHTML += `
      <tr>
        <td>${f.date}</td>
        <td>${f.id}</td>
        <td>${f.service}</td>
        <td>${f.montant} €</td>
        <td>
          <span class="badge ${f.statut=='Enviada'?'sent':'not'}">
            ${f.statut}
          </span>
        </td>
        <td>
          <span class="action" onclick="envoyer(${i})">📤</span>
          <span class="action" onclick="window.print()">🖨️</span>
          <span class="action" onclick="supprimer(${i})">❌</span>
        </td>
      </tr>
    `;
  });
}

function envoyer(i){
  db[i].statut="Enviada";
  localStorage.setItem("facturesDB", JSON.stringify(db));
  afficherDB();
}

function supprimer(i){
  if(confirm("¿Eliminar la factura?")){
    db.splice(i,1);
    localStorage.setItem("facturesDB", JSON.stringify(db));
    afficherDB();
  }
}

afficherDB();
</script>
