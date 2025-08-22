async function getJSON(url, opts = {}) {
  const res = await fetch(url, {
    headers: {'Content-Type': 'application/json'},
    credentials: 'same-origin',
    ...opts
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

async function refreshCount() {
  try {
    const data = await getJSON('/api/cart');
    document.getElementById('cartCount').textContent = data.items.reduce((a,i)=>a+i.qty,0);
  } catch (e) { /* ignore */ }
}

async function addToCart(id) {
  await getJSON('/api/cart/add', {method: 'POST', body: JSON.stringify({id, qty: 1})});
  await refreshCount();
}

async function removeFromCart(id) {
  await getJSON('/api/cart/remove', {method: 'POST', body: JSON.stringify({id})});
  await renderCart();
  await refreshCount();
}

async function renderCart() {
  const wrap = document.getElementById('cartContainer');
  if (!wrap) return;
  const data = await getJSON('/api/cart');
  if (data.items.length === 0) {
    wrap.innerHTML = '<div class="empty">Your cart is empty. Go add some fun GIFs!</div>';
    return;
  }
  let rows = data.items.map(i => `
    <tr>
      <td><img src="${i.url}" alt="${i.name}" style="width:72px;height:72px;object-fit:cover;border-radius:10px"></td>
      <td>${i.name}</td>
      <td>$${i.price.toFixed(2)}</td>
      <td>${i.qty}</td>
      <td class="right">$${i.line_total.toFixed(2)}</td>
      <td class="right"><button class="btn secondary" onclick="removeFromCart(${i.id})">Remove</button></td>
    </tr>
  `).join('');
  wrap.innerHTML = `
    <table class="table">
      <thead><tr><th></th><th>Item</th><th>Price</th><th>Qty</th><th class="right">Line Total</th><th></th></tr></thead>
      <tbody>${rows}</tbody>
      <tfoot>
        <tr><td colspan="4" class="right"><strong>Total</strong></td><td class="right"><strong>$${data.total.toFixed(2)}</strong></td><td></td></tr>
      </tfoot>
    </table>
  `;
}

async function checkout() {
  try {
    const res = await getJSON('/api/checkout', {method: 'POST'});
    alert('Order placed!\nOrder ID: ' + res.order_id + '\nPlaced at: ' + res.placed_at);
    await renderCart();
    await refreshCount();
  } catch (e) {
    alert('Checkout failed: ' + e.message);
  }
}

async function clearCart() {
  const data = await getJSON('/api/cart');
  await Promise.all(data.items.map(i => getJSON('/api/cart/remove', {method: 'POST', body: JSON.stringify({id: i.id})})));
  await renderCart();
  await refreshCount();
}

// Hook up events
document.addEventListener('DOMContentLoaded', async () => {
  document.querySelectorAll('.add-to-cart').forEach(btn => {
    btn.addEventListener('click', () => addToCart(parseInt(btn.dataset.id)));
  });

  const checkoutBtn = document.getElementById('checkoutBtn');
  if (checkoutBtn) checkoutBtn.addEventListener('click', checkout);

  const clearBtn = document.getElementById('clearBtn');
  if (clearBtn) clearBtn.addEventListener('click', clearCart);

  await refreshCount();
  await renderCart();
});
