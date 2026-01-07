const API_BASE_URL = 'http://localhost:8000/api';

document.addEventListener('DOMContentLoaded', loadOrders);

document.getElementById('confirmPaymentForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const confirmData = {
        order_id: document.getElementById('confirmOrderId').value,
        utr_reference: document.getElementById('utrReference').value
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/payments/confirm/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(confirmData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to confirm payment');
        }
        
        const result = await response.json();
        
        alert(result.message);
        document.getElementById('confirmPaymentForm').reset();
        loadOrders();
        
    } catch (error) {
        alert(`Error: ${error.message}`);
        console.error('Error:', error);
    }
});

document.getElementById('refreshOrdersBtn').addEventListener('click', loadOrders);

document.getElementById('checkSingleOrderBtn').addEventListener('click', async () => {
    const orderId = document.getElementById('checkOrderId').value;
    if (!orderId) {
        alert('Please enter an Order ID');
        return;
    }
    
    await checkSingleOrderStatus(orderId);
});

async function loadOrders() {
    try {
        const response = await fetch(`${API_BASE_URL}/orders/`);
        
        if (!response.ok) {
            throw new Error('Failed to load orders');
        }
        
        const orders = await response.json();
        renderOrdersTable(orders);
        
    } catch (error) {
        console.error('Error loading orders:', error);
        alert('Failed to load orders');
    }
}

function renderOrdersTable(orders) {
    const tbody = document.getElementById('ordersTableBody');
    tbody.innerHTML = '';
    
    if (orders.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" style="text-align: center;">No orders found</td></tr>';
        return;
    }
    
    orders.forEach(order => {
        const row = document.createElement('tr');
        
        // Format date
        const date = new Date(order.created_at);
        const formattedDate = date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
        
        row.innerHTML = `
            <td>${order.order_id}</td>
            <td>₹${order.amount}</td>
            <td><span class="status ${order.status.toLowerCase()}">${order.status}</span></td>
            <td>${formattedDate}</td>
            <td>${order.utr_reference || '-'}</td>
            <td>
                <button onclick="checkSingleOrderStatus('${order.order_id}')" class="btn btn-secondary" style="padding: 5px 10px; font-size: 14px;">
                    Check Status
                </button>
            </td>
        `;
        
        tbody.appendChild(row);
    });
}

async function checkSingleOrderStatus(orderId) {
    try {
        const response = await fetch(`${API_BASE_URL}/orders/${orderId}`);
        
        if (!response.ok) {
            throw new Error('Order not found');
        }
        
        const status = await response.json();
        
        const resultDiv = document.getElementById('orderStatusResult');
        resultDiv.innerHTML = `
            <div class="alert alert-success">
                <h4>Order Status</h4>
                <p><strong>Order ID:</strong> ${status.order_id}</p>
                <p><strong>Amount:</strong> ₹${status.amount}</p>
                <p><strong>Status:</strong> <span class="status ${status.status.toLowerCase()}">${status.status}</span></p>
                <p><strong>Created:</strong> ${new Date(status.created_at).toLocaleString()}</p>
                ${status.utr_reference ? `<p><strong>UTR Reference:</strong> ${status.utr_reference}</p>` : ''}
            </div>
        `;
        resultDiv.classList.remove('hidden');
        
        // Also refresh the orders table
        loadOrders();
        
    } catch (error) {
        const resultDiv = document.getElementById('orderStatusResult');
        resultDiv.innerHTML = `
            <div class="alert alert-error">
                Error: ${error.message}
            </div>
        `;
        resultDiv.classList.remove('hidden');
    }
}