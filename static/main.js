const socket = io();
let lastTradePrice = null;

/* Charts */
const tradeChart = new Chart(document.getElementById("tradeChart").getContext("2d"), {
    type:"line",
    data:{ labels:[], datasets:[{
        label:"Price",
        data:[],
        borderColor:"#1ca3ff",
        backgroundColor:"rgba(28,163,255,0.25)",
        fill:true,
        tension:0.3
    }]},
    options:{ plugins:{ legend:{ labels:{ color:"#a0b0c0" }}}}
});

const depthChart = new Chart(document.getElementById("depthChart").getContext("2d"), {
    type:"bar",
    data:{ labels:[], datasets:[
        { label:"BUY", data:[], backgroundColor:"rgba(0,255,200,0.7)" },
        { label:"SELL", data:[], backgroundColor:"rgba(255,83,112,0.7)" }
    ]},
    options:{ plugins:{ legend:{ labels:{ color:"#a0b0c0" }}}}
});

/* Tables */
function updateTable(id, orders, cls){
    const t=document.getElementById(id);
    t.innerHTML="<tr><th>Price</th><th>Qty</th></tr>";
    orders.forEach((o,i)=>{
        const r=t.insertRow();
        r.className=cls;
        r.insertCell(0).innerText=o.price;
        r.insertCell(1).innerText=o.qty;
        if(i===0 && cls==="buy") r.classList.add("best-buy");
        if(i===0 && cls==="sell") r.classList.add("best-sell");
    });
}

function updateTradeTable(trades){
    const t=document.getElementById("tradeTable");
    t.innerHTML="<tr><th>Price</th><th>Qty</th><th>Time</th></tr>";
    trades.slice(-50).forEach(tr=>{
        const r=t.insertRow();
        r.insertCell(0).innerText=tr.price;
        r.insertCell(1).innerText=tr.qty;
        r.insertCell(2).innerText=new Date(tr.ts*1000).toLocaleTimeString();
        if(lastTradePrice!==null){
            if(tr.price>lastTradePrice) r.classList.add("up","new-trade");
            if(tr.price<lastTradePrice) r.classList.add("down","new-trade");
        } else r.classList.add("new-trade");
        lastTradePrice=tr.price;
    });
    t.scrollTop = t.scrollHeight;
}

/* Ticker */
function updateTicker(trades){
    const t=document.getElementById("tickerContent");
    t.innerHTML="";
    trades.slice(-20).forEach(tr=>{
        const s=document.createElement("span");
        s.innerText=`${tr.side} ${tr.qty}@${tr.price}`;
        s.style.background=tr.side==="BUY"?"rgba(0,255,200,0.25)":"rgba(255,83,112,0.25)";
        s.style.color=tr.side==="BUY"? "#00ffc8":"#ff5370";
        t.appendChild(s);
    });
}

/* Socket updates */
socket.on("update_orders",data=>{
    updateTable("buyTable",data.buys,"buy");
    updateTable("sellTable",data.sells,"sell");
    updateTradeTable(data.trades);

    tradeChart.data.labels=data.trades.map(t=>new Date(t.ts*1000).toLocaleTimeString());
    tradeChart.data.datasets[0].data=data.trades.map(t=>t.price);
    tradeChart.update();

    depthChart.data.labels=[...data.buys.map(b=>b.price).reverse(),...data.sells.map(s=>s.price)];
    depthChart.data.datasets[0].data=[...data.buys.map(b=>b.qty).reverse(),...Array(data.sells.length).fill(0)];
    depthChart.data.datasets[1].data=[...Array(data.buys.length).fill(0),...data.sells.map(s=>s.qty)];
    depthChart.update();

    updateTicker(data.trades.map(tr=>({
        side:data.buys.find(b=>b.price===tr.price)?"BUY":"SELL",
        ...tr
    })));
});

/* Order Form */
document.getElementById("orderForm").addEventListener("submit",e=>{
    e.preventDefault();
    fetch("/submit_order",{method:"POST",body:new FormData(e.target)});
    e.target.reset();
});
document.getElementById("generateBtn").addEventListener("click",()=>socket.emit("generate_random_orders"));
