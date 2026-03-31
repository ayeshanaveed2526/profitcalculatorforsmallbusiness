let chart;

function loadData() {
    fetch('/data')
    .then(res => res.json())
    .then(data => {

        document.getElementById('revenue').innerText = data.total_revenue;
        document.getElementById('profit').innerText = data.total_profit;

        let profits = data.sales.map(s => s.profit);
        let labels = data.sales.map(s => s.date);

        if(chart) chart.destroy();

        const ctx = document.getElementById('profitChart');
        chart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Daily Profit',
                    data: profits
                }]
            }
        });
    });
}

function addSale() {
    fetch('/add', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            box_cost: document.getElementById('box').value,
            decoration_cost: document.getElementById('deco').value,
            delivery_cost: document.getElementById('delivery').value,
            selling_price: document.getElementById('sell').value
        })
    }).then(() => loadData());
}

function exportExcel() {
    window.location.href = "/export";
}

function calculateBreakEven() {
    fetch('/breakeven', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            fixed_cost: document.getElementById('fixed').value,
            variable_cost: document.getElementById('var').value,
            selling_price: document.getElementById('price').value
        })
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById('breakevenResult').innerText =
            "Units needed to break even: " + data.units_needed;
    });
}

window.onload = loadData;