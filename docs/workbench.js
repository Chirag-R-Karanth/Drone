const steps = [
  ["logic","Wire the IMU","Unplug USB. Use the upper four wires only. Check VIN, GND, A4 to SDA and A5 to SCL on the specified level-shifted breakout."],
  ["frame","Check orientation","Point +X forward and +Y left. Upload MODE 0. At 115200 baud check positive roll with the right edge down and positive pitch with the nose up."],
  ["logic","Check the receiver","Power off. Follow the three lower connections. Use i-BUS SERVO. Verify all channels and radio-loss behavior in MODE 0 with motors disconnected."],
  ["frame","Lay out the arms","Label motors 1 through 4 clockwise from front left. Secure the frame. Keep propellers off. Verify screw clearance and cable routing."],
  ["power","Inspect power paths","Keep the battery disconnected during assembly. Review polarity and check for a short. Follow the full guide for current-limited power checks before attaching the Uno."],
  ["esc","Trace each signal","With power removed, confirm D2 through D5 correspond to M1 through M4. Check the common ground. Insulate each unused BEC lead separately. Stop here for a bench review."]
];
const parts = [["Uno R3",1],["IMU",1],["Radio pair",1],["Frame",1],["Motors",4],["ESCs",4],["Prop pairs",2],["Battery",1],["Charger",1],["UBEC",1],["Cell alarm",1],["Cables and fittings",1],["Test equipment",1],["Shipping and taxes",1]];
function totals(prices){
  return parts.reduce((sum,[,qty],i)=>sum+Math.round((prices[i]||0)*100)*qty,0)/100;
}
if(typeof document!=="undefined"){
  const get=id=>document.getElementById(id);
  let index=0;
  const checked = steps.map(()=>false);
  function show(){
    const [file,title,detail]=steps[index];
    get("counter").textContent="STEP "+(index+1)+" / "+steps.length;
    get("drawing").src=file+".svg";
    get("drawing").alt=title;
    get("title").textContent=title;
    get("detail").textContent=detail;
    get("done").checked=checked[index];
    get("progress").value=checked.filter(Boolean).length;
    get("back").disabled=index===0;
    get("next").disabled=index===steps.length-1;
  }
  get("done").onchange=e=>{checked[index]=e.target.checked;show()};
  get("back").onclick=()=>{index--;show()};
  get("next").onclick=()=>{index++;show()};
  show();
  const format=n=>n.toLocaleString("en-IN",{maximumFractionDigits:2});
  const rows=parts.map(([name,qty])=>{
    const tr=get("parts").insertRow();
    tr.insertCell().textContent=name;
    tr.insertCell().textContent=qty;
    const input=document.createElement("input");
    input.type="number";input.min=0;input.step=".01";input.placeholder="—";
    input.setAttribute("aria-label",name+" INR");
    tr.insertCell().append(input);
    input.oninput=update;
    return [input,tr.insertCell()];
  });
  function update(){
    const prices=rows.map(([field,cell],i)=>{
      const price=field.value!==""&&field.validity.valid?field.valueAsNumber:null;
      cell.textContent=price===null?"—":format(Math.round(price*100)*parts[i][1]/100);
      return price;
    });
    get("total").textContent="₹"+format(totals(prices))+" · "+prices.filter(v=>v===null).length+" unpriced";
    return prices;
  }
  get("export").onclick=()=>{
    const prices=update();
    const csv=["Part,Quantity,INR per unit,INR total",...parts.map(([name,q],i)=>
      [name,q,prices[i],prices[i]===null?"":Math.round(prices[i]*100)*q/100].join(",")),
      "Subtotal,,,"+totals(prices)].join("\n");
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));
    a.download="uno-budget.csv";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  update();
}
if(typeof module!=="undefined")module.exports={steps,parts,totals};
