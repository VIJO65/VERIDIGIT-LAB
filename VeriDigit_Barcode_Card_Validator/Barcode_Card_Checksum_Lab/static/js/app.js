document.addEventListener("DOMContentLoaded", () => {
    const moduleElement = document.querySelector("[data-module]");
    if (!moduleElement) return;

    const moduleName = moduleElement.dataset.module;
    const calculateForm = document.getElementById("calculate-form");
    const validateForm = document.getElementById("validate-form");
    const calculateInput = document.getElementById("calculate-input");
    const validateInput = document.getElementById("validate-input");
    const calculateResult = document.getElementById("calculate-result");
    const validateResult = document.getElementById("validate-result");
    const useSuggestedButton = document.getElementById("use-suggested-button");
    const referenceNumber = document.getElementById("reference-number");
    const runButton = document.getElementById("run-simulation");
    const runAllButton = document.getElementById("run-all-simulations");
    const errorType = document.getElementById("error-type");
    const simulationMessage = document.getElementById("simulation-message");
    const simulationResults = document.getElementById("simulation-results");
    let validReference = "";
    let suggestedReference = "";

    async function apiRequest(url, body) {
        const options = body
            ? {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(body)
            }
            : { method: "GET" };

        const response = await fetch(url, options);
        const result = await response.json();
        if (!response.ok || result.success === false) {
            throw new Error(result.error || "Something went wrong.");
        }
        return result;
    }

    function showBox(element, type, title, message, extraHtml = "") {
        element.hidden = false;
        element.className = `result-box ${type}`;
        element.innerHTML = `<strong>${escapeHtml(title)}</strong><div>${escapeHtml(message)}</div>${extraHtml}`;
    }

    function escapeHtml(value) {
        return String(value).replace(/[&<>"']/g, character => ({
            "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
        })[character]);
    }

    function setReference(number) {
        validReference = number;
        referenceNumber.textContent = number;
        runButton.disabled = false;
        runAllButton.disabled = false;
        simulationMessage.textContent = "Valid reference selected. You can now run an error simulation.";
    }

    calculateForm.addEventListener("submit", async event => {
        event.preventDefault();
        calculateResult.hidden = true;
        try {
            const result = await apiRequest(`/api/${moduleName}/calculate`, {
                data_digits: calculateInput.value
            });
            const extra = `<p>Completed number (shown only in this calculator):</p><code>${escapeHtml(result.completed_number)}</code><p>You can manually type a complete number in the validation section when you are ready to test it.</p>`;
            showBox(calculateResult, "success", `Calculated check digit: ${result.check_digit}`, "The final digit has been calculated using the selected algorithm. This result is not transferred to the validator or simulator.", extra);
        } catch (error) {
            showBox(calculateResult, "error", "Could not calculate", error.message);
        }
    });

    validateForm.addEventListener("submit", async event => {
        event.preventDefault();
        validateResult.hidden = true;
        useSuggestedButton.hidden = true;
        suggestedReference = "";
        try {
            const result = await apiRequest(`/api/${moduleName}/validate`, {
                number: validateInput.value
            });

            if (result.is_valid) {
                const extra = `<p>Supplied check digit: <code>${escapeHtml(result.supplied_check_digit)}</code> · Calculated check digit: <code>${escapeHtml(result.expected_check_digit)}</code></p>`;
                showBox(validateResult, "success", "VALID NUMBER", result.message, extra);
                setReference(result.number);
            } else {
                suggestedReference = result.suggested_valid_number;
                const extra = `<p>Supplied check digit: <code>${escapeHtml(result.supplied_check_digit)}</code> · Expected check digit: <code>${escapeHtml(result.expected_check_digit)}</code></p><p>Recomputed reference: <code>${escapeHtml(suggestedReference)}</code></p>`;
                showBox(validateResult, "error", "INVALID CHECK DIGIT", result.message, extra);
                useSuggestedButton.hidden = false;
                validReference = "";
                referenceNumber.textContent = "Select a valid reference number to start";
                runButton.disabled = true;
                runAllButton.disabled = true;
            }
        } catch (error) {
            showBox(validateResult, "error", "Could not validate", error.message);
        }
    });

    useSuggestedButton.addEventListener("click", () => {
        if (!suggestedReference) return;
        setReference(suggestedReference);
        simulationMessage.textContent = "The recomputed reference from your manually entered number is ready for simulation. It is a constructed reference, not proof of the original intended number.";
        useSuggestedButton.hidden = true;
    });

    function renderReport(result) {
        if (result.skipped) {
            return `<article class="report-card"><div class="report-card-top"><h3>${escapeHtml(result.error_type)}</h3><span class="badge undetected">SKIPPED</span></div><p class="report-detail">${escapeHtml(result.error)}</p></article>`;
        }
        const badgeClass = result.detected ? "detected" : "undetected";
        const statusLabel = result.detected ? "DETECTED" : "UNDETECTED";
        return `
            <article class="report-card">
                <div class="report-card-top">
                    <h3>${escapeHtml(result.error_label)}</h3>
                    <span class="badge ${badgeClass}">${statusLabel}</span>
                </div>
                <div class="report-values">
                    <div><span>Original valid number</span><code>${escapeHtml(result.original_number)}</code></div>
                    <div><span>Modified number</span><code>${escapeHtml(result.modified_number)}</code></div>
                </div>
                <p class="report-detail"><b>Type of error:</b> ${escapeHtml(result.error_label)}. ${escapeHtml(result.details)}</p>
                <p class="report-detail"><b>Result:</b> ${escapeHtml(result.message)}</p>
                <p class="report-detail">Modified number's supplied check digit: ${escapeHtml(result.modified_supplied_check_digit)} · Expected check digit: ${escapeHtml(result.modified_expected_check_digit)}</p>
            </article>`;
    }

    async function refreshStatistics() {
        try {
            const response = await apiRequest(`/api/${moduleName}/statistics`);
            const stats = response.statistics;
            document.getElementById("stat-total").textContent = stats.total;
            document.getElementById("stat-detected").textContent = stats.detected;
            document.getElementById("stat-undetected").textContent = stats.undetected;
            const tbody = document.getElementById("stats-table");
            if (!stats.by_type.length) {
                tbody.innerHTML = '<tr><td colspan="4" class="empty-cell">No simulations have been run yet.</td></tr>';
                return;
            }
            const labels = {
                single_digit: "One wrong digit",
                adjacent_swap: "Adjacent digits swapped",
                non_adjacent_swap: "Non-adjacent digits swapped",
                multiple_digit: "Multiple digits changed"
            };
            tbody.innerHTML = stats.by_type.map(row => `
                <tr>
                    <td>${escapeHtml(labels[row.error_type] || row.error_type)}</td>
                    <td>${row.total}</td>
                    <td>${row.detected}</td>
                    <td>${row.undetected}</td>
                </tr>`).join("");
        } catch (error) {
            simulationMessage.textContent = error.message;
        }
    }

    runButton.addEventListener("click", async () => {
        if (!validReference) return;
        runButton.disabled = true;
        simulationMessage.textContent = "Running selected error simulation...";
        try {
            const response = await apiRequest(`/api/${moduleName}/simulate`, {
                original_number: validReference,
                error_type: errorType.value
            });
            simulationResults.innerHTML = renderReport(response.result);
            simulationMessage.textContent = "Simulation complete. The report shows whether the checksum caught the mistake.";
            await refreshStatistics();
        } catch (error) {
            simulationMessage.textContent = error.message;
        } finally {
            runButton.disabled = false;
        }
    });

    runAllButton.addEventListener("click", async () => {
        if (!validReference) return;
        runAllButton.disabled = true;
        simulationMessage.textContent = "Running all error tests...";
        try {
            const response = await apiRequest(`/api/${moduleName}/simulate-all`, {
                original_number: validReference
            });
            simulationResults.innerHTML = response.results.map(renderReport).join("");
            simulationMessage.textContent = "All available error tests are complete. Review the report and summary below.";
            await refreshStatistics();
        } catch (error) {
            simulationMessage.textContent = error.message;
        } finally {
            runAllButton.disabled = false;
        }
    });

    refreshStatistics();
});
