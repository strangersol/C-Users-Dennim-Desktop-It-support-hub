let currentTicketId = null;

document.addEventListener('DOMContentLoaded', function() {
    checkLoginStatus();
    setupEventListeners();
});

function checkLoginStatus() {
    fetch('/api/admin/tickets')
        .then(response => {
            if (response.ok) {
                showDashboard();
                loadTickets();
            } else {
                showLoginPage();
            }
        })
        .catch(() => showLoginPage());
}

function showLoginPage() {
    document.getElementById('loginPage').style.display = 'flex';
    document.getElementById('dashboardPage').style.display = 'none';
}

function showDashboard() {
    document.getElementById('loginPage').style.display = 'none';
    document.getElementById('dashboardPage').style.display = 'block';
    document.getElementById('username-display').textContent = localStorage.getItem('username') || 'Admin';
}

function setupEventListeners() {
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }

    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }

    const refreshBtn = document.getElementById('refreshBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', loadTickets);
    }

    const statusFilter = document.getElementById('statusFilter');
    if (statusFilter) {
        statusFilter.addEventListener('change', loadTickets);
    }
}

async function handleLogin(e) {
    e.preventDefault();

    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    try {
        const response = await fetch('/api/admin/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();

        if (response.ok) {
            localStorage.setItem('username', username);
            showDashboard();
            loadTickets();
        } else {
            showLoginError(data.message || 'Invalid credentials');
        }
    } catch (error) {
        showLoginError('Connection error');
    }
}

function showLoginError(message) {
    const errorDiv = document.getElementById('loginError');
    const errorText = document.getElementById('loginErrorText');
    errorText.textContent = message;
    errorDiv.style.display = 'block';
}

async function handleLogout() {
    try {
        await fetch('/api/admin/logout', { method: 'POST' });
        localStorage.removeItem('username');
        showLoginPage();
        document.getElementById('loginForm').reset();
    } catch (error) {
        console.error('Logout error:', error);
    }
}

async function loadTickets() {
    try {
        const statusFilter = document.getElementById('statusFilter').value;
        const url = `/api/admin/tickets${statusFilter ? '?status=' + statusFilter : ''}`;
        
        const response = await fetch(url);
        
        if (!response.ok) {
            if (response.status === 401) {
                showLoginPage();
                return;
            }
            throw new Error('Failed to load tickets');
        }

        const tickets = await response.json();
        displayTickets(tickets);
        loadStats();
    } catch (error) {
        console.error('Error loading tickets:', error);
    }
}

function displayTickets(tickets) {
    const tbody = document.getElementById('ticketsBody');
    const ticketCount = document.getElementById('ticketCount');

    if (tickets.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; padding: 20px;">No tickets found</td></tr>';
        ticketCount.textContent = '(0)';
        return;
    }

    ticketCount.textContent = `(${tickets.length})`;
    tbody.innerHTML = tickets.map(ticket => `
        <tr>
            <td>#${ticket.id}</td>
            <td>${formatDate(ticket.created_date)}</td>
            <td>
                <span class="status-badge status-${ticket.status}">
                    ${getStatusText(ticket.status)}
                </span>
            </td>
            <td>${ticket.email}</td>
            <td>${ticket.phone}</td>
            <td>${ticket.company || '-'}</td>
            <td>
                <button class="btn btn-sm" onclick="viewTicket(${ticket.id})">View</button>
                <button class="btn btn-sm btn-danger" onclick="deleteTicketConfirm(${ticket.id})">Delete</button>
            </td>
        </tr>
    `).join('');

    addStatusBadgeCss();
}

function addStatusBadgeCss() {
    if (!document.getElementById('status-badge-style')) {
        const style = document.createElement('style');
        style.id = 'status-badge-style';
        style.textContent = `
            .status-badge {
                display: inline-block;
                padding: 0.4rem 0.8rem;
                border-radius: 20px;
                font-size: 0.85rem;
                font-weight: 600;
            }
            .status-open {
                background: #d4edda;
                color: #155724;
            }
            .status-in_progress {
                background: #fff3cd;
                color: #856404;
            }
            .status-closed {
                background: #d1ecf1;
                color: #0c5460;
            }
            .btn-sm {
                padding: 0.4rem 0.8rem;
                font-size: 0.85rem;
                margin-right: 0.25rem;
            }
        `;
        document.head.appendChild(style);
    }
}

function getStatusText(status) {
    const statuses = {
        'open': 'Open',
        'in_progress': 'In Progress',
        'closed': 'Closed'
    };
    return statuses[status] || status;
}

async function viewTicket(ticketId) {
    try {
        const response = await fetch(`/api/admin/ticket/${ticketId}`);
        
        if (!response.ok) {
            alert('Error loading ticket');
            return;
        }

        const ticket = await response.json();
        displayTicketModal(ticket);
    } catch (error) {
        console.error('Error loading ticket:', error);
        alert('Error loading ticket');
    }
}

function displayTicketModal(ticket) {
    currentTicketId = ticket.id;

    document.getElementById('modalTicketId').textContent = ticket.id;
    document.getElementById('modalEmail').textContent = ticket.email;
    document.getElementById('modalPhone').textContent = ticket.phone;
    document.getElementById('modalStatus').value = ticket.status;

    document.getElementById('ticketModal').style.display = 'flex';
}

function closeTicketModal() {
    document.getElementById('ticketModal').style.display = 'none';
    currentTicketId = null;
}

async function saveTicketStatus() {
    if (!currentTicketId) return;

    const status = document.getElementById('modalStatus').value;

    try {
        const response = await fetch(`/api/admin/ticket/${currentTicketId}/status`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ status })
        });

        if (response.ok) {
            closeTicketModal();
            loadTickets();
            alert('Ticket status updated successfully');
        } else {
            alert('Error updating ticket status');
        }
    } catch (error) {
        console.error('Error updating ticket:', error);
        alert('Error updating ticket');
    }
}

function deleteTicketConfirm(ticketId = null) {
    const id = ticketId || currentTicketId;
    if (!id) return;

    if (confirm('Are you sure you want to delete this ticket?')) {
        deleteTicket(id);
        if (ticketId) {
            loadTickets();
        } else {
            closeTicketModal();
            loadTickets();
        }
    }
}

async function deleteTicket(ticketId) {
    try {
        const response = await fetch(`/api/admin/ticket/${ticketId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            alert('Error deleting ticket');
        }
    } catch (error) {
        console.error('Error deleting ticket:', error);
        alert('Error deleting ticket');
    }
}

async function loadStats() {
    try {
        const response = await fetch('/api/admin/stats');
        const stats = await response.json();

        document.getElementById('statTotal').textContent = stats.total;
        document.getElementById('statOpen').textContent = stats.open;
        document.getElementById('statInProgress').textContent = stats.in_progress;
        document.getElementById('statClosed').textContent = stats.closed;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('ru-RU') + ' ' + date.toLocaleTimeString('ru-RU', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
}

document.addEventListener('click', function(e) {
    const modal = document.getElementById('ticketModal');
    if (e.target === modal) {
        closeTicketModal();
    }
});