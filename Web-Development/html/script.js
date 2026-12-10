// ===================================
// 1. ROOMMATE DATA AND LOCAL STORAGE
// ===================================
const roommates = ["Roommate 1", "Roommate 2", "Roommate 3"];

function loadData(key) {
  try {
    const data = JSON.parse(localStorage.getItem(key));
    return Array.isArray(data) ? data : [];
  } catch (error) {
    return [];
  }
}

let expenses = loadData("expenses");
let chores = loadData("chores");

function saveExpenses() {
  localStorage.setItem("expenses", JSON.stringify(expenses));
}

function saveChores() {
  localStorage.setItem("chores", JSON.stringify(chores));
}

// ===================================
// 2. DARK MODE
// ===================================
function toggleTheme() {
  document.body.classList.toggle("dark-mode");
  let theme = document.body.classList.contains("dark-mode") ? "dark" : "light";
  localStorage.setItem("theme", theme);
}

function loadTheme() {
  if (localStorage.getItem("theme") === "dark") {
    document.body.classList.add("dark-mode");
  }
}

// ===================================
// 3. COMMON FUNCTIONS
// ===================================
function formatMoney(amount) {
  return "\u20B9" + Number(amount).toFixed(2);
}

function getTodayDate() {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return year + "-" + month + "-" + day;
}

function getTotalExpenses() {
  return expenses.reduce(function(total, expense) {
    return total + Number(expense.amount);
  }, 0);
}

// ===================================
// 4. DASHBOARD
// ===================================
function updateDashboard() {
  let totalElement = document.getElementById("totalExpenses");
  let pendingElement = document.getElementById("pendingTasks");

  if (totalElement) {
    totalElement.textContent = formatMoney(getTotalExpenses());
  }

  if (pendingElement) {
    let pending = chores.filter(function(chore) {
      return !chore.completed;
    }).length;
    pendingElement.textContent = pending;
  }
}

// ===================================
// 5. EXPENSE MANAGER
// ===================================
const expenseForm = document.getElementById("expenseForm");
const dateInput = document.getElementById("expenseDate");

if (dateInput) {
  dateInput.value = getTodayDate();
}

if (expenseForm) {
  expenseForm.addEventListener("submit", function(event) {
    event.preventDefault();

    let description = document.getElementById("description").value.trim();
    let amount = Number(document.getElementById("amount").value);
    let category = document.getElementById("category").value;
    let paidBy = document.getElementById("paidBy").value;
    let date = dateInput.value;

    if (!description || !Number.isFinite(amount) || amount <= 0 || !date) {
      alert("Please enter valid expense details.");
      return;
    }

    let expense = {
      id: Date.now(),
      description: description,
      amount: amount,
      category: category,
      paidBy: paidBy,
      date: date
    };

    expenses.push(expense);
    saveExpenses();
    displayExpenses();
    updateDashboard();

    expenseForm.reset();
    dateInput.value = getTodayDate();

    alert("Expense added successfully!");
  });
}

function displayExpenses() {
  let expenseList = document.getElementById("expenseList");
  if (!expenseList) return;

  expenseList.innerHTML = "";

  if (expenses.length === 0) {
    expenseList.innerHTML =
      "<tr><td colspan='6'>No expenses added yet.</td></tr>";
    return;
  }

  expenses.forEach(function(expense) {
    let row = document.createElement("tr");

    let values = [
      expense.description,
      expense.category,
      formatMoney(expense.amount),
      expense.paidBy,
      expense.date
    ];

    values.forEach(function(value) {
      let cell = document.createElement("td");
      cell.textContent = value;
      row.appendChild(cell);
    });

    let actionCell = document.createElement("td");
    let deleteButton = document.createElement("button");
    deleteButton.textContent = "Delete";

    deleteButton.addEventListener("click", function() {
      if (confirm("Delete this expense?")) {
        deleteExpense(expense.id);
      }
    });

    actionCell.appendChild(deleteButton);
    row.appendChild(actionCell);
    expenseList.appendChild(row);
  });
}

function deleteExpense(id) {
  expenses = expenses.filter(function(expense) {
    return expense.id !== id;
  });

  saveExpenses();
  displayExpenses();
  updateDashboard();
  calculateSettlement();
  displayAnalytics();
}

// ===================================
// 6. SMART SETTLEMENT
// ===================================
function calculateSettlement() {
  const results = document.getElementById("settlementResults");
  if (!results) return;

  results.innerHTML = "";

  // Always use the latest saved data
  expenses = loadData("expenses");

  function addText(tag, text) {
    const el = document.createElement(tag);
    el.textContent = text;
    results.appendChild(el);
  }

  if (expenses.length === 0) {
    addText("p", "No expenses added yet. Add expenses first on the Expenses page.");
    return;
  }

  // Work in paise (integers) to avoid decimal errors
  const totalPaise = expenses.reduce(function(sum, e) {
    return sum + Math.round(Number(e.amount) * 100);
  }, 0);
  const sharePaise = totalPaise / roommates.length;

  const balances = roommates.map(function(name) {
    const paidPaise = expenses
      .filter(function(e) { return e.paidBy === name; })
      .reduce(function(sum, e) {
        return sum + Math.round(Number(e.amount) * 100);
      }, 0);

    return {
      name: name,
      paid: paidPaise / 100,
      balance: Math.round(paidPaise - sharePaise) / 100
    };
  });

  addText("p", "Total Expenses: " + formatMoney(totalPaise / 100) +
    " | Equal Share: " + formatMoney(sharePaise / 100));

  addText("h3", "Individual Balances");

  balances.forEach(function(person) {
    let text = person.name + " paid " + formatMoney(person.paid) + " - ";

    if (person.balance > 0.005) {
      text += "should receive " + formatMoney(person.balance);
    } else if (person.balance < -0.005) {
      text += "needs to pay " + formatMoney(Math.abs(person.balance));
    } else {
      text += "is settled";
    }

    addText("p", text);
  });

  const debtors = balances
    .filter(function(p) { return p.balance < -0.005; })
    .map(function(p) { return { name: p.name, amount: -p.balance }; });

  const creditors = balances
    .filter(function(p) { return p.balance > 0.005; })
    .map(function(p) { return { name: p.name, amount: p.balance }; });

  addText("h3", "Suggested Payments");

  let i = 0;
  let j = 0;
  let hasPayment = false;

  while (i < debtors.length && j < creditors.length) {
    const payment = Math.min(debtors[i].amount, creditors[j].amount);

    if (payment > 0.005) {
      addText("p", debtors[i].name + " pays " + creditors[j].name +
        " " + formatMoney(payment));
      hasPayment = true;
    }

    debtors[i].amount -= payment;
    creditors[j].amount -= payment;

    if (debtors[i].amount < 0.005) i++;
    if (creditors[j].amount < 0.005) j++;
  }

  if (!hasPayment) {
    addText("p", "All roommates are settled!");
  }
}
// ===================================
// 7. CHORE MANAGER
// ===================================
const choreForm = document.getElementById("choreForm");
const dueDateInput = document.getElementById("dueDate");

if (dueDateInput) {
  dueDateInput.value = getTodayDate();
}

if (choreForm) {
  choreForm.addEventListener("submit", function(event) {
    event.preventDefault();

    let taskName = document.getElementById("taskName").value.trim();
    let assignedTo = document.getElementById("assignedTo").value;
    let dueDate = dueDateInput.value;

    if (!taskName || !dueDate) {
      alert("Please fill all chore details.");
      return;
    }

    let chore = {
      id: Date.now(),
      taskName: taskName,
      assignedTo: assignedTo,
      dueDate: dueDate,
      completed: false
    };

    chores.push(chore);
    saveChores();
    displayChores();
    updateDashboard();

    choreForm.reset();
    dueDateInput.value = getTodayDate();

    alert("Chore added successfully!");
  });
}

function displayChores() {
  let choreList = document.getElementById("choreList");
  if (!choreList) return;

  choreList.innerHTML = "";

  if (chores.length === 0) {
    choreList.textContent = "No chores added yet.";
    return;
  }

  chores.forEach(function(chore) {
    let item = document.createElement("div");
    item.className = "chore-item";

    let task = document.createElement("h3");
    task.textContent = chore.taskName;

    let assigned = document.createElement("p");
    assigned.textContent = "Assigned to: " + chore.assignedTo;

    let date = document.createElement("p");
    date.textContent = "Due date: " + chore.dueDate;

    let status = document.createElement("p");
    status.textContent = chore.completed ? "Completed" : "Pending";
    if (chore.completed) {
      status.className = "completed";
    }

    let button = document.createElement("button");
    button.textContent = chore.completed ? "Mark Pending" : "Mark Complete";
    button.addEventListener("click", function() {
      toggleChore(chore.id);
    });

    let deleteButton = document.createElement("button");
    deleteButton.textContent = "Delete";
    deleteButton.className = "delete-btn";
    deleteButton.addEventListener("click", function() {
      if (confirm("Delete this chore?")) {
        deleteChore(chore.id);
      }
    });

    item.append(task, assigned, date, status, button, deleteButton);
    choreList.appendChild(item);
  });
}

function toggleChore(id) {
  chores = chores.map(function(chore) {
    if (chore.id === id) {
      chore.completed = !chore.completed;
    }
    return chore;
  });

  saveChores();
  displayChores();
  updateDashboard();
}

function deleteChore(id) {
  chores = chores.filter(function(chore) {
    return chore.id !== id;
  });

  saveChores();
  displayChores();
  updateDashboard();
}

// ===================================
// 8. ANALYTICS
// ===================================
function displayAnalytics() {
  let totalElement = document.getElementById("analyticsTotal");
  let countElement = document.getElementById("expenseCount");
  let breakdown = document.getElementById("categoryBreakdown");

  if (!breakdown) return;

  let total = getTotalExpenses();

  if (totalElement) {
    totalElement.textContent = formatMoney(total);
  }

  if (countElement) {
    countElement.textContent = expenses.length;
  }

  breakdown.innerHTML = "";

  if (expenses.length === 0) {
    breakdown.textContent = "Add expenses to view analytics.";
    return;
  }

  let categoryTotals = {};

  expenses.forEach(function(expense) {
    let category = expense.category;
    if (categoryTotals[category] === undefined) {
      categoryTotals[category] = 0;
    }
    categoryTotals[category] += Number(expense.amount);
  });

  for (let category in categoryTotals) {
    let amount = categoryTotals[category];
    let percentage = (amount / total) * 100;

    let heading = document.createElement("h3");
    heading.textContent = category + " - " + formatMoney(amount);

    let container = document.createElement("div");
    container.className = "bar-container";

    let bar = document.createElement("div");
    bar.className = "bar";
    bar.style.width = percentage + "%";

    container.appendChild(bar);
    breakdown.append(heading, container);
  }
}

// ===================================
// 9. INITIALIZE ALL PAGES
// ===================================
loadTheme();
updateDashboard();
displayExpenses();
displayChores();
calculateSettlement();
displayAnalytics();
