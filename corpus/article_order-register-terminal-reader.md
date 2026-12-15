---
url: https://help.taxdome.com/article/order-register-terminal-reader
category: Run your firm
title: Accept in-person card payments with a terminal reader
---

# Accept in-person card payments with a terminal reader

A terminal reader lets you charge a client’s card in person, right from TaxDome, instead of recording an offline payment or sending a payment link. This article covers buying a reader, registering it, and using it to take a payment.

Note

 This feature is available to US firms on TaxDome Payments.

If you already have a Stripe Terminal reader, skip Step 1 and go straight to Step 2 to register it.

## Step 1: Order and pay for a reader

Tip

 See terminal reader pricing and terms for processing rates, fees, and hardware ownership terms before you order.

To buy a reader without leaving TaxDome:

- Go to Settings > Integrations > Payments from the left menu bar.
- On the TaxDome Payments card, in the Accept in-person card payments box, click Terminal shop.

- In the Shop tab, click a reader—Stripe Reader S700 or S710—then click Add to cart.

Note

 The S700 and S710 have the same hardware, but the S710 adds built-in cellular (4G/LTE) for places where Wi-Fi isn’t reliable, like a client’s office or a pop-up desk. Cellular is off by default— turn it on for the location before you register the reader. For a reader that stays at your front desk, the S700 is enough.

- Click View cart, then complete checkout: enter your shipping information and pay for the reader with a card.
- Track your order in the Orders tab. Each row shows the date, status, total, and shipping address; click an order to see its full shipping and payment details, or to cancel it.

Readers typically arrive within 3–7 business days, shipped directly to your office.

Note

 Only firm owners and admins can order a reader.

## Step 2: Register and set up the reader

Registration always happens in your Stripe dashboard, not in TaxDome, and only once the reader arrives—checkout doesn’t offer the option to pre-assign it to a location, so this applies whether you bought it through TaxDome or elsewhere.

### Create a location

A location—the physical place in Stripe where you accept in-person payments—is required first: readers must be assigned to a location before they can be registered.

If you don’t have one yet, in your Stripe dashboard:

- On the Terminal > Locations page, click Create Location.

- Enter a name and a valid address.
- Click Done.

If your firm has more than one office, create a location for each one—locations are set up and managed separately in Stripe.

Tip

 See Stripe’s guide on managing locations for more detail.

### Register the reader

To register, in your Stripe dashboard, go to Payments > Terminal, then:

- Reader ordered through TaxDome: On the Hardware orders tab, find your order once its status is Shipped or Delivered, click the three dots (⋯) next to it, then click Register. Select the reader, click + Register, then give it a name and choose a location.
- Reader bought elsewhere: On the Readers tab, click Register reader, then register it by pairing code, serial number, or order number.

Note

 If you’re already using one of these readers with a different Stripe account or payment provider, reset the device and disconnect it from that account first, then register it to your TaxDome Payments account as described above.

### Complete first-time setup

An internet connection is required both to set up and to use the reader—Wi-Fi, Ethernet through the optional hub or dock, or cellular on the S710. On first launch, after choosing a language and connecting to Wi-Fi, the reader may need a firmware update—this can take up to 20 minutes.

- Connect the reader to power using the included USB-C cable and power adapter, then hold the power button (right side) until the screen turns on.
- Swipe right from the left edge of the screen, tap Settings, and enter the admin passcode—07139 by default.
- Tap WiFi settings, choose your network, and connect.
- Choose a language and complete the firmware update if prompted.

See Stripe’s guide on setting up Stripe Reader S700/S710 for more detail.

- If the reader shipped with a separate battery, install it first: remove the back cover, insert the battery with the gold connectors aligned, then replace the cover.
- Connect the reader to power using the included cable, plugged into the port marked with a lightning bolt symbol, then hold the power button (right side) until the screen turns on.
- Swipe right from the left edge of the screen, tap Settings, and enter the admin passcode—07139 by default.
- Tap WiFi settings, choose your network, and connect.

See Stripe’s guide on setting up BBPOS WisePOS E for more detail.

Customize your reader

 Add your firm’s branding to the reader with a custom splash screen —the screen it shows between payments. You can also rename the reader, set a custom admin passcode, and change the screen timeout— see all options.

## Step 3: Charge a client on the reader

Once a reader is registered, it’s available as a payment method. Clients can pay with any major debit or credit card, including American Express.

You can also link the reader to a Kiosk tablet so clients can pay by card on the reader during office visits.

To charge a client:

- Open the invoice and click Pay invoice—for example, from the three-dots menu next to the invoice in Billing > Invoices. You can also select and pay off multiple invoices within the same client account.

Note

 If an invoice already has a payment in progress—for example, an ACH payment that takes a few business days to clear—it shows as In progress and can’t be charged again until that payment finishes. Wait for it to clear, or refresh the invoice to check its current status.

- Under In-person payment methods, select the reader you want to use. Readers are listed by name and Stripe location.

- Click Charge $[amount]. The amount to charge is editable, so you’re not limited to charging the full balance due—use this to split a payment between cash and card, for example. The payment technology fee doesn’t apply to terminal payments, and no other charge can be added on top—the client pays exactly this amount.

Note

 If your firm is part of the Beta program, the payment technology fee (Beta) applies to credit card payments on the reader.

- Ask the client to tap, insert, or swipe their card on the reader while TaxDome shows Waiting for card. You can still click Cancel at this point if needed.

Once the payment succeeds, TaxDome confirms the invoice was paid and updates its status automatically—no manual step is needed to record it. The reader never prompts for a tip. Terminal payments reconcile the same way as online payments, so your existing QuickBooks integration keeps working without changes.

The terminal has no printer, so the client gets their receipt by email or as a copy you print.

### Technology fee on the reader (Beta)

Work in progress

The functionality is being developed and currently available for Beta users. Docs on using the feature are being prepared.

If a client pays the payment technology fee, it also applies to their credit card payments on the reader. It uses the same settings and exceptions as online payments, including for payments clients start in Kiosk. When you select a reader to charge an invoice or a prepayment, a note under the reader shows the credit card total, including the fee. The Charge button still shows the amount without the fee.

Before the client taps or inserts their card, the reader shows the amount and, under it, the credit card total. A credit card is charged the total with the fee; debit and prepaid cards are charged the amount without it. The receipt shows the fee as a separate Payment technology fee row.

### Send or print a receipt

TaxDome creates a PDF receipt for every successful terminal payment, including earlier ones. It shows your firm’s details, the payment number, date and amount, the card used, how it was read, and the authorization details.

If the client has an email address on file, the receipt is attached to their payment confirmation email, next to the invoice PDF. For a prepayment, it’s attached to the email confirming the amount was posted to their account. It’s also attached to your team’s payment notification emails.

To print the receipt or forward it yourself—for example, when the client has no email address on file:

- Go to Billing > Payments from the left menu bar, or open the Billing > Payments tab in the client’s account.
- Click the three dots next to the payment and select Download receipt. You can also open the payment and select Download receipt from its three-dots menu.

The downloaded file is the same receipt the client gets by email. Download receipt is available for terminal payments and requires the Manage payments access right. It stays available after a refund, because the receipt records the original charge.

### Was this article helpful?

Thank you for your feedback!

 Thank you for your feedback!
