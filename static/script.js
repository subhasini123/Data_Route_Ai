document.addEventListener("DOMContentLoaded", function () {

    // ELEMENTS

    const navigationButtons = document.querySelectorAll(".nav-item");
    const pages = document.querySelectorAll(".page-section");

    const pageTitle = document.getElementById("pageTitle");
    const breadcrumb = document.getElementById("breadcrumb");
    const pageSubtitle = document.getElementById("pageSubtitle");

    const form = document.getElementById("optimizationForm");
    const button = document.getElementById("optimizeButton");

    const resultContent = document.getElementById("resultContent");
    const message = document.getElementById("message");

    const comparisonSection = document.getElementById("comparisonSection");

    const analyticsEmpty = document.getElementById("analyticsEmpty");
    const analyticsContent = document.getElementById("analyticsContent");

    const overviewRecommendation =
        document.getElementById("overviewRecommendation");

    const activityList = document.getElementById("activityList");

    const comparisonCount =
        document.getElementById("comparisonCount");


    // VARIABLES

    let latestRoutes = [];
    let latestData = null;
    let optimizationHistory = [];

    let destinationData = [];
    let destinationChartResizeTimer;


    // PAGE CONFIGURATION

    const pageInformation = {

        overview: {
            title: "Cloud Intelligence Overview",
            subtitle: "Monitor cloud routes and optimize your data transfers."
        },

        optimizer: {
            title: "Route Optimizer",
            subtitle: "Configure your data transfer and find the best eligible route."
        },

        comparison: {
            title: "Route Comparison",
            subtitle: "Compare eligible routes using cost and network performance."
        },

        analytics: {
            title: "Performance Analytics",
            subtitle: "Explore route analytics and collected network measurements."
        }

    };


    // SIDEBAR NAVIGATION

    function showPage(pageName) {

        pages.forEach(page => {
            page.classList.remove("active");
        });

        navigationButtons.forEach(button => {
            button.classList.remove("active");
        });

        const selectedPage = document.getElementById(pageName + "View");

        if (!selectedPage) return;

        selectedPage.classList.add("active");

        const selectedButton = document.querySelector(
            `.nav-item[data-view="${pageName}"]`
        );

        if (selectedButton) {
            selectedButton.classList.add("active");
        }

        pageTitle.textContent = pageInformation[pageName].title;

        pageSubtitle.textContent = pageInformation[pageName].subtitle;

        breadcrumb.textContent =
            "WORKSPACE / " + pageName.toUpperCase();

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });


        // LOAD ANALYTICS DATA

        if (pageName === "analytics") {

            loadDestinationPerformance();

            if (latestRoutes.length > 0) {

                setTimeout(() => {
                    renderAnalytics(latestRoutes);
                }, 100);

            }

        }

    }


    navigationButtons.forEach(button => {

        button.addEventListener("click", function () {

            showPage(this.dataset.view);

        });

    });


    // QUICK ACTION BUTTONS

    document.querySelectorAll("[data-go]").forEach(button => {

        button.addEventListener("click", function () {

            showPage(this.dataset.go);

        });

    });



    // OPTIMIZATION FORM

    form.addEventListener("submit", async function (event) {

        event.preventDefault();

        const volume =
            Number(document.getElementById("volume").value);

        const latency =
            Number(document.getElementById("latency").value);


        if (!Number.isFinite(volume) || volume <= 0 ||
            !Number.isFinite(latency) || latency <= 0) {

            showMessage(
                "Please enter valid positive values.",
                "error"
            );

            return;

        }


        button.disabled = true;

        button.textContent = "Analyzing Routes...";

        showMessage(
            "Analyzing cloud routes using ML predictions...",
            "info"
        );


        try {

            const response = await fetch("/api/optimize", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

            body: JSON.stringify({

    volume_gb: volume,

    max_latency: latency,

    source_cloud: document.getElementById("sourceCloud").value,

    destination_cloud: document.getElementById("destinationCloud").value

})

            });


            const data = await response.json();


            if (!response.ok) {

                throw new Error(
                    data.error || "Optimization failed"
                );

            }


            if (data.message) {

                latestRoutes = [];
                latestData = null;

                resultContent.innerHTML = `

                    <div class="empty-state">

                        <div class="empty-icon">!</div>

                        <h3>No Suitable Route Found</h3>

                        <p>Try increasing the maximum latency.</p>

                    </div>

                `;


                comparisonSection.innerHTML = "";

                comparisonCount.textContent = "No Routes";

                analyticsContent.hidden = true;

                analyticsEmpty.hidden = false;


                overviewRecommendation.innerHTML = `

                    <div class="overview-empty">

                        <h3>No suitable route found</h3>

                        <p>Try another optimization request.</p>

                    </div>

                `;


                showMessage(data.message, "warning");

                return;

            }


            if (!Array.isArray(data.all_routes) ||
                data.all_routes.length === 0) {

                throw new Error(
                    "No route comparison data received."
                );

            }


            latestRoutes = data.all_routes;

            latestData = data;


            renderRecommendation(data);

            renderComparison(data.all_routes);

            renderAnalytics(data.all_routes);

            renderOverview(data);

            addActivity(data, volume, latency);


            showMessage(
                "Optimization completed successfully!",
                "success"
            );


        }

        catch (error) {

            console.error(error);

            showMessage(
                "Error: " + error.message,
                "error"
            );

        }

        finally {

            button.disabled = false;

            button.innerHTML =
                'Run Optimization <span>→</span>';

        }

    });



    // RECOMMENDATION CARD

    function renderRecommendation(data) {

        const time = data.transfer_time || {};

        resultContent.innerHTML = `

            <div class="recommendation">

                <p class="section-label">BEST MATCHING ROUTE</p>

                <h2>${escapeHTML(data.recommended_route)}</h2>

                <p class="route-path">

                    ${escapeHTML(data.source)}

                    → ${escapeHTML(data.destination)}

                </p>


                <div class="result-metrics">

                    <div class="metric">
                        <span>Estimated Cost</span>
                        <strong>
                            $${Number(data.estimated_cost).toFixed(2)}
                        </strong>
                    </div>

                    <div class="metric">
                        <span>Predicted Latency</span>
                        <strong>
                            ${Number(data.predicted_latency).toFixed(2)} ms
                        </strong>
                    </div>

                    <div class="metric">
                        <span>Bandwidth</span>
                        <strong>
                            ${Number(data.bandwidth)} Mbps
                        </strong>
                    </div>

                    <div class="metric">
                        <span>Route Score</span>
                        <strong>
                            ${Number(data.route_score).toFixed(2)} / 100
                        </strong>
                    </div>

                </div>


                <div class="transfer-info">

                    <h3>Estimated Transfer Time</h3>

                    <p>

                        ${Number(time.hours || 0)} Hours,

                        ${Number(time.minutes || 0)} Minutes,

                        ${Number(time.remaining_seconds || 0)} Seconds

                    </p>

                </div>

            </div>

        `;

    }



    // ROUTE COMPARISON

    function renderComparison(routes) {

        comparisonCount.textContent =
            routes.length + " Routes Found";

        comparisonSection.innerHTML = `

            <div class="table-container">

                <table>

                    <thead>

                        <tr>
                            <th>Rank</th>
                            <th>Cloud Route</th>
                            <th>Cost</th>
                            <th>Predicted Latency</th>
                            <th>Bandwidth</th>
                            <th>Score</th>
                        </tr>

                    </thead>


                    <tbody>

                        ${routes.map((route, index) => `

                            <tr>

                                <td>
                                    <span class="rank-badge">
                                        ${index + 1}
                                    </span>
                                </td>

                                <td>
                                    <strong>
                                        ${escapeHTML(route.name)}
                                    </strong>
                                </td>

                                <td>
                                    $${Number(route.cost).toFixed(2)}
                                </td>

                                <td>
                                    ${Number(route.predicted_latency).toFixed(2)} ms
                                </td>

                                <td>
                                    ${Number(route.bandwidth)} Mbps
                                </td>

                                <td class="score-cell">
                                    ${Number(route.route_score).toFixed(2)}
                                </td>

                            </tr>

                        `).join("")}

                    </tbody>

                </table>

            </div>

        `;

    }



    // OVERVIEW RECOMMENDATION

    function renderOverview(data) {

        overviewRecommendation.innerHTML = `

            <div class="overview-result">

                <div class="recommended-label">
                    <span class="status-dot"></span>
                    RECOMMENDED ROUTE
                </div>

                <h2>
                    ${escapeHTML(data.recommended_route)}
                </h2>

                <p>
                    ${escapeHTML(data.source)}
                    → ${escapeHTML(data.destination)}
                </p>


                <div class="overview-metrics">

                    <div>
                        <small>Estimated Cost</small>
                        <strong>
                            $${Number(data.estimated_cost).toFixed(2)}
                        </strong>
                    </div>

                    <div>
                        <small>Predicted Latency</small>
                        <strong>
                            ${Number(data.predicted_latency).toFixed(2)} ms
                        </strong>
                    </div>

                    <div>
                        <small>Route Score</small>
                        <strong>
                            ${Number(data.route_score).toFixed(2)}
                        </strong>
                    </div>

                </div>


                <button class="secondary-button" id="viewResultButton">
                    View Full Recommendation →
                </button>

            </div>

        `;


        document.getElementById("viewResultButton")
            .addEventListener("click", function () {

                showPage("optimizer");

            });


        document.getElementById("overviewRouteCount").textContent =
            latestRoutes.length;

    }



    // ACTIVITY HISTORY

    function addActivity(data, volume, latency) {

        const activity = {

            route: data.recommended_route,

            cost: data.estimated_cost,

            volume: volume,

            latency: latency,

            time: new Date().toLocaleTimeString()

        };


        optimizationHistory.unshift(activity);


        if (optimizationHistory.length > 5) {

            optimizationHistory.pop();

        }


        activityList.innerHTML = optimizationHistory.map(item => `

            <div class="activity-item">

                <div class="activity-icon">✓</div>

                <div class="activity-details">

                    <strong>
                        ${escapeHTML(item.route)}
                    </strong>

                    <small>
                        ${item.volume} GB · Maximum latency ${item.latency} ms
                    </small>

                </div>

                <div class="activity-cost">

                    <strong>
                        $${Number(item.cost).toFixed(2)}
                    </strong>

                    <small>${item.time}</small>

                </div>

            </div>

        `).join("");

    }



    // EXISTING ROUTE ANALYTICS

    function renderAnalytics(routes) {

        analyticsEmpty.hidden = true;

        analyticsContent.hidden = false;


        requestAnimationFrame(function () {

            drawBarChart(
                "costChart",
                routes,
                "cost",
                "$",
                "Cost"
            );

            drawBarChart(
                "latencyChart",
                routes,
                "predicted_latency",
                "",
                "Latency"
            );

            drawBarChart(
                "scoreChart",
                routes,
                "route_score",
                "",
                "Score"
            );

            drawBarChart(
                "bandwidthChart",
                routes,
                "bandwidth",
                "",
                "Bandwidth"
            );

        });

    }



    // EXISTING BAR CHART

    function drawBarChart(
        canvasId,
        routes,
        key,
        prefix,
        label
    ) {

        const canvas = document.getElementById(canvasId);

        if (!canvas) return;


        const container = canvas.parentElement;

        const width = Math.max(container.clientWidth, 280);

        const height = 300;

        const ratio = window.devicePixelRatio || 1;


        canvas.width = width * ratio;

        canvas.height = height * ratio;

        canvas.style.width = width + "px";

        canvas.style.height = height + "px";


        const ctx = canvas.getContext("2d");

        ctx.setTransform(ratio, 0, 0, ratio, 0, 0);

        ctx.clearRect(0, 0, width, height);


        const values = routes.map(route => {

            const value = Number(route[key]);

            return Number.isFinite(value)
                ? Math.max(0, value)
                : 0;

        });


        const maxValue = Math.max(...values, 1);

        const left = 48;
        const right = 18;
        const top = 20;
        const bottom = 75;


        const chartWidth = width - left - right;

        const chartHeight = height - top - bottom;


        ctx.strokeStyle = "#e9edf3";

        ctx.lineWidth = 1;

        ctx.font = "10px DM Sans";

        ctx.fillStyle = "#8491a3";

        ctx.textAlign = "right";


        for (let i = 0; i <= 4; i++) {

            const y = top + (chartHeight / 4) * i;

            ctx.beginPath();

            ctx.moveTo(left, y);

            ctx.lineTo(width - right, y);

            ctx.stroke();


            const value = maxValue * (1 - i / 4);

            ctx.fillText(
                value.toFixed(0),
                left - 8,
                y + 4
            );

        }


        const slotWidth = chartWidth / routes.length;

        const barWidth = Math.min(42, slotWidth * 0.55);


        routes.forEach((route, index) => {

            const value = values[index];

            const barHeight =
                (value / maxValue) * chartHeight;

            const x = left + index * slotWidth +
                (slotWidth - barWidth) / 2;

            const y = top + chartHeight - barHeight;


            const gradient = ctx.createLinearGradient(
                0, y, 0, top + chartHeight
            );


            if (index === 0) {

                gradient.addColorStop(0, "#21a179");

                gradient.addColorStop(1, "#63c7a4");

            }

            else {

                gradient.addColorStop(0, "#477fc0");

                gradient.addColorStop(1, "#8eb5e0");

            }


            ctx.fillStyle = gradient;

            roundRect(
                ctx,
                x,
                y,
                barWidth,
                Math.max(barHeight, 2),
                6
            );

            ctx.fill();


            ctx.fillStyle = "#253449";

            ctx.font = "bold 10px DM Sans";

            ctx.textAlign = "center";


            ctx.fillText(
                prefix + value.toFixed(1),
                x + barWidth / 2,
                Math.max(y - 9, 12)
            );


            ctx.save();

            ctx.translate(
                x + barWidth / 2,
                top + chartHeight + 18
            );

            ctx.rotate(-0.35);

            ctx.font = "10px DM Sans";

            ctx.fillStyle = "#68778c";

            ctx.textAlign = "right";


            ctx.fillText(
                shortName(route.name),
                0,
                0
            );

            ctx.restore();

        });


        ctx.fillStyle = "#64748b";

        ctx.font = "10px DM Sans";

        ctx.textAlign = "left";

        ctx.fillText(label, 4, 12);

    }



    // ROUNDED BAR

    function roundRect(ctx, x, y, width, height, radius) {

        radius = Math.min(
            radius,
            width / 2,
            height / 2
        );

        ctx.beginPath();

        ctx.moveTo(x + radius, y);

        ctx.lineTo(x + width - radius, y);

        ctx.quadraticCurveTo(
            x + width, y,
            x + width, y + radius
        );

        ctx.lineTo(
            x + width,
            y + height - radius
        );

        ctx.quadraticCurveTo(
            x + width,
            y + height,
            x + width - radius,
            y + height
        );

        ctx.lineTo(x + radius, y + height);

        ctx.quadraticCurveTo(
            x,
            y + height,
            x,
            y + height - radius
        );

        ctx.lineTo(x, y + radius);

        ctx.quadraticCurveTo(
            x,
            y,
            x + radius,
            y
        );

        ctx.closePath();

    }



    // ROUTE LABEL

    function shortName(name) {

        return String(name)
            .replace("Microsoft ", "")
            .replace("Google Cloud", "Google")
            .replace("Within Same Cloud", "Same Cloud");

    }



    // ==================================================
    // NEW FEATURE: DESTINATION PERFORMANCE API
    // ==================================================


    // LOAD COLLECTED DESTINATION DATA

    async function loadDestinationPerformance() {

        const loading =
            document.getElementById("destinationLoading");

        const content =
            document.getElementById("destinationContent");

        const errorBox =
            document.getElementById("destinationError");


        if (!loading || !content || !errorBox) return;


        loading.hidden = false;

        content.hidden = true;

        errorBox.hidden = true;


        try {

            const response = await fetch(
                "/api/destination-performance"
            );


            const data = await response.json();


            if (!response.ok) {

                throw new Error(
                    data.error ||
                    "Unable to load destination data."
                );

            }


            if (!Array.isArray(data.destinations) ||
                data.destinations.length === 0) {

                throw new Error(
                    "No destination records found."
                );

            }


            destinationData = data.destinations;


            // UPDATE KPI CARDS

            document.getElementById(
                "destinationTotalMeasurements"
            ).textContent =
                Number(data.total_measurements).toLocaleString();


            document.getElementById(
                "destinationCount"
            ).textContent =
                data.total_destinations;


            const bestDestination = destinationData[0];


            document.getElementById(
                "bestDestinationLatency"
            ).textContent =
                Number(bestDestination.average_latency).toFixed(2)
                + " ms";


            document.getElementById(
                "bestDestinationName"
            ).textContent =
                bestDestination.destination;


            // UPDATE DESTINATION TABLE

            renderDestinationTable(destinationData);


            // DRAW DESTINATION CHART

            requestAnimationFrame(function () {

                drawDestinationChart(destinationData);

            });


            loading.hidden = true;

            content.hidden = false;


        }

        catch (error) {

            console.error(
                "Destination API Error:",
                error
            );

            loading.hidden = true;

            errorBox.hidden = false;

            errorBox.textContent = error.message;

        }

    }



    // RENDER DESTINATION TABLE

    function renderDestinationTable(destinations) {

        const tableBody =
            document.getElementById("destinationTableBody");

        if (!tableBody) return;


        tableBody.innerHTML = destinations.map(
            (item, index) => {

                const isBest = index === 0;

                return `

                    <tr class="${isBest ? "destination-best-row" : ""}">

                        <td>${index + 1}</td>

                        <td>
                            <strong>
                                ${escapeHTML(item.destination)}
                            </strong>
                        </td>

                        <td>
                            ${Number(
                                item.total_measurements
                            ).toLocaleString()}
                        </td>

                        <td>
                            ${Number(
                                item.average_latency
                            ).toFixed(2)} ms
                        </td>

                        <td>
                            ${Number(
                                item.minimum_latency
                            ).toFixed(2)} ms
                        </td>

                        <td>
                            ${Number(
                                item.maximum_latency
                            ).toFixed(2)} ms
                        </td>

                        <td>

                            <span class="${
                                isBest
                                    ? "destination-best-badge"
                                    : "destination-normal-badge"
                            }">

                                ${
                                    isBest
                                        ? "Lowest Average"
                                        : "Measured"
                                }

                            </span>

                        </td>

                    </tr>

                `;

            }
        ).join("");

    }



    // DRAW DESTINATION LATENCY CHART

    function drawDestinationChart(destinations) {

        const canvas =
            document.getElementById("destinationLatencyChart");

        if (!canvas) return;


        const container = canvas.parentElement;

        const width = Math.max(
            container.clientWidth,
            280
        );

        const height = 300;

        const ratio = window.devicePixelRatio || 1;


        canvas.width = width * ratio;

        canvas.height = height * ratio;

        canvas.style.width = width + "px";

        canvas.style.height = height + "px";


        const ctx = canvas.getContext("2d");

        ctx.setTransform(
            ratio,
            0,
            0,
            ratio,
            0,
            0
        );

        ctx.clearRect(
            0,
            0,
            width,
            height
        );


        const values = destinations.map(item =>
            Number(item.average_latency)
        );


        const maxValue = Math.max(...values, 1);


        const left = 58;
        const right = 20;
        const top = 25;
        const bottom = 85;


        const chartWidth = width - left - right;

        const chartHeight = height - top - bottom;


        // GRID LINES

        ctx.font = "11px Arial";

        ctx.fillStyle = "#64748b";

        ctx.strokeStyle = "#e9edf3";

        ctx.lineWidth = 1;


        for (let i = 0; i <= 4; i++) {

            const y =
                top + chartHeight * i / 4;


            ctx.beginPath();

            ctx.moveTo(left, y);

            ctx.lineTo(width - right, y);

            ctx.stroke();


            const value =
                maxValue * (1 - i / 4);


            ctx.textAlign = "right";

            ctx.fillText(
                value.toFixed(1),
                left - 8,
                y + 4
            );

        }


        // BARS

        const slotWidth =
            chartWidth / destinations.length;

        const barWidth = Math.min(
            45,
            slotWidth * 0.55
        );


        destinations.forEach((item, index) => {

            const value = values[index];

            const barHeight =
                (value / maxValue) * chartHeight;


            const x =
                left +
                index * slotWidth +
                (slotWidth - barWidth) / 2;


            const y =
                top + chartHeight - barHeight;


            // BEST DESTINATION GREEN

            ctx.fillStyle =
                index === 0
                    ? "#21a179"
                    : "#477fc0";


            ctx.fillRect(
                x,
                y,
                barWidth,
                Math.max(barHeight, 2)
            );


            // VALUE LABEL

            ctx.fillStyle = "#253449";

            ctx.font = "bold 10px Arial";

            ctx.textAlign = "center";


            ctx.fillText(
                value.toFixed(2),
                x + barWidth / 2,
                Math.max(y - 8, 14)
            );


            // DESTINATION NAME

            ctx.save();

            ctx.translate(
                x + barWidth / 2,
                top + chartHeight + 18
            );

            ctx.rotate(-0.35);

            ctx.fillStyle = "#68778c";

            ctx.font = "10px Arial";

            ctx.textAlign = "right";


            ctx.fillText(
                item.destination,
                0,
                0
            );

            ctx.restore();

        });

    }



    // REFRESH DESTINATION DATA BUTTON

    const refreshDestinationButton =
        document.getElementById("refreshDestinationData");


    if (refreshDestinationButton) {

        refreshDestinationButton.addEventListener(
            "click",
            loadDestinationPerformance
        );

    }



    // RESPONSIVE CHARTS

    let resizeTimer;


    window.addEventListener("resize", function () {

        clearTimeout(resizeTimer);


        resizeTimer = setTimeout(function () {

            const analyticsPage =
                document.getElementById("analyticsView");


            if (analyticsPage &&
                analyticsPage.classList.contains("active")) {


                // EXISTING ROUTE CHARTS

                if (latestRoutes.length > 0) {

                    renderAnalytics(latestRoutes);

                }


                // NEW DESTINATION CHART

                if (destinationData.length > 0) {

                    drawDestinationChart(destinationData);

                }

            }

        }, 200);

    });



    // MESSAGE HELPER

    function showMessage(text, type) {

        message.textContent = text;

        message.className =
            "message message-" + type;

    }



    // HTML ESCAPE

    function escapeHTML(value) {

        return String(value).replace(
            /[&<>"']/g,
            function (character) {

                const entities = {

                    "&": "&amp;",
                    "<": "&lt;",
                    ">": "&gt;",
                    '"': "&quot;",
                    "'": "&#39;"

                };

                return entities[character];

            }
        );

    }


});