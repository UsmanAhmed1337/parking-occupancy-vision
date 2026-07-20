Chart.register(ChartDataLabels);

function fetchCarCountCSV() {
    return fetch('../data/cars_in_log.csv') 
        .then(response => response.text())
        .then(data => {
            const rows = data.split('\n').slice(1); 
            const timestamps = [];
            const cars = [];

            rows.forEach(row => {
                const [timestamp, carCount] = row.split(',');
                timestamps.push(timestamp);
                const carNumber = Number(carCount);
                cars.push(carNumber);
            });

            return { timestamps, cars };
        });
}

fetchCarCountCSV().then(carData => {
    const ctx = document.getElementById('carNumberChart').getContext('2d');
    const carNumberChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: carData.timestamps,
            datasets: [{
                label: 'Number of Cars',
                data: carData.cars,
                borderColor: '#00d2d3',
                backgroundColor: 'rgba(192, 192, 255, 0.3)',
                fill: true
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    labels: {
                        color: '#d3d3d3',
                        font: { family: "Raleway" }
                    }
                },
                title: {
                    display: true,
                    text: 'Cars In Over Time',
                    font: { size: 25, family: "Raleway" },
                    color: '#d3d3d3',
                    padding: { top: 10, bottom: 30 }
                },
                datalabels: {
                    display: false,
                    color: '#FFFFFF',  
                    font: {
                        weight: 'bold',
                        family: "Raleway"
                    }
                }
            },
            scales: {
                x: {
                    ticks: { color: '#d3d3d3' },
                    grid: { color: '#2a3f5d' },
                    title: {
                        display: true,
                        text: 'Timestamp',
                        color: '#d3d3d3',
                        font: { family: "Raleway", size: 14 }
                    }
                },
                y: {
                    ticks: { color: '#d3d3d3' },
                    grid: { color: '#2a3f5d' },
                    title: {
                        display: true,
                        text: 'Number of Cars',
                        color: '#d3d3d3',
                        font: { family: "Raleway", size: 14 }
                    }
                }
            }
        }
    });
});

function fetchBoothTimeCountCSV() {
    return fetch('../data/car_durations.csv') 
        .then(response => response.text())
        .then(data => {
            const rows = data.split('\n').slice(1); 
            const carNumber = [];
            const timeSpent = [];

            rows.forEach(row => {
                const [carID, startTime, endTime, duration] = row.split(',');
                const durationNum = Number(duration);
                if(durationNum > 3) {
                    carNumber.push(carID);
                    timeSpent.push(durationNum);
                }
            });
            return { carNumber, timeSpent };
        });
}

fetchBoothTimeCountCSV().then(boothData => {
    const ctx = document.getElementById('boothTimeChart').getContext('2d');
    const boothTimeChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: boothData.carNumber,
            datasets: [{
                label: 'Time Spent (minutes)',
                data: boothData.timeSpent,
                backgroundColor: 'rgba(192, 192, 255, 0.3)',
                borderColor: '#00d2d3',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    labels: {
                        color: '#d3d3d3',
                        font: { family: "Raleway" }
                    }
                },
                title: {
                    display: true,
                    text: 'Car Time Spent at Booth 1',
                    font: { size: 25, family: "Raleway" },
                    color: '#d3d3d3',
                    padding: { top: 10, bottom: 30 }
                },
                datalabels: {
                    display: false,
                    color: '#d3d3d3',  
                    font: {
                        weight: 'bold',
                        family: "Raleway"
                    }
                }
            },
            scales: {
                x: {
                    ticks: { color: '#d3d3d3' },
                    grid: { color: '#2a3f5d' },
                    title: {
                        display: true,
                        text: 'Car Number',
                        color: '#d3d3d3',
                        font: { family: "Raleway", size: 14 }
                    }
                },
                y: {
                    ticks: { color: '#d3d3d3' },
                    grid: { color: '#2a3f5d' },
                    title: {
                        display: true,
                        text: 'Time Spent (seconds)',
                        color: '#d3d3d3',
                        font: { family: "Raleway", size: 14 }
                    }
                }
            }
        }
    });
});
