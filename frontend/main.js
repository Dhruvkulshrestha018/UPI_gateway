const API_BASE_URL = 'http://localhost:8000/api';

document.getElementById('createOrderForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const orderData = {
        order_id: document.getElementById('orderId').value,
        amount: parseFloat(document.getElementById('amount').value),
        merchant_upi_id: document.getElementById('merchantUpiId').value,
        merchant_name: document.getElementById('merchantName').value,
        webhook_url: document.getElementById('webhookUrl').value || null
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}/orders/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(orderData)
        });
        
        if (!response.ok) {
            throw new Error('Failed to create order');
        }
        
        const order = await response.json();
        
        // Display QR code
        document.getElementById('qrCodeImage').src = order.qr_code_url;
        document.getElementById('displayOrderId').textContent = order.order_id;
        document.getElementById('displayAmount').textContent = order.amount;
        document.getElementById('displayUpiId').textContent = order.merchant_upi_id;
        
        // Show payment display
        document.getElementById('paymentDisplay').classList.remove('hidden');
        document.getElementById('noPaymentMessage').classList.add('hidden');
        
        // Store current order ID for status checking
        window.currentOrderId = order.order_id;
        
        // Start polling for status
        startPolling(order.order_id);
        
        alert('QR Code generated successfully!');
        
    } catch (error) {
        alert(`Error: ${error.message}`);
        console.error('Error:', error);
    }
});

document.getElementById('checkStatusBtn')?.addEventListener('click', async () => {
    if (!window.currentOrderId) return;
    
    await checkOrderStatus(window.currentOrderId);
});

async function checkOrderStatus(orderId) {
    try {
        const response = await fetch(`${API_BASE_URL}/orders/${orderId}`);
        
        if (!response.ok) {
            throw new Error('Failed to fetch order status');
        }
        
        const status = await response.json();
        
        // Update status display
        const statusElement = document.getElementById('displayStatus');
        statusElement.textContent = status.status;
        statusElement.className = `status ${status.status.toLowerCase()}`;
        
        // If status is success, stop polling
        if (status.status === 'SUCCESS') {
            stopPolling();
            alert('Payment successful!');
        }
        
        return status;
        
    } catch (error) {
        console.error('Error checking status:', error);
        return null;
    }
}

let pollingInterval;

function startPolling(orderId) {
    // Clear any existing polling
    if (pollingInterval) {
        clearInterval(pollingInterval);
    }
    
    // Poll every 5 seconds
    pollingInterval = setInterval(async () => {
        const status = await checkOrderStatus(orderId);
        if (status && status.status === 'SUCCESS') {
            stopPolling();
        }
    }, 5000);
}

function stopPolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }
}

// Initial setup
document.addEventListener('DOMContentLoaded', () => {
    console.log('UPI Payment Prototype loaded');
});