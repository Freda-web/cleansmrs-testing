const stripe = Stripe('pk_test_REDACTED');
const elements = stripe.elements();
const card = elements.create('card');
card.mount('#card-element');

const form = document.getElementById('payment-form');
form.addEventListener('submit', async (e) => {
    e.preventDefault();

    const {client_secret} = await fetch('/create-payment-intent/', {
        method: 'POST',
    }).then(r => r.json());

    const {error} = await stripe.confirmCardPayment(client_secret, {
        payment_method: {
            card: card,
        }
    });

    if (error) {
        document.getElementById('payment-message').textContent = error.message;
    } else {
        window.location.href = '/payment-success/';
    }
});
