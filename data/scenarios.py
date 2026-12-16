"""Realistic Indian merchant profiles and moment-of-need scenarios for Paytm DukaanKavach."""

MERCHANT_SCENARIOS = [
    {
        "id": "kirana_bengaluru",
        "merchant_name": "Sri Balaji Kirana & Provisions",
        "owner_name": "Ramesh Gowda",
        "city": "Bellandur, Bengaluru",
        "pincode": "560103",
        "language": "kn",
        "language_label": "Kannada + English",
        "soundbox_id": "SB-BLR-88412",
        "daily_avg_upi_inr": 14800,
        "active_days_30d": 29,
        "recent_events": [
            {
                "id": "restock_surge",
                "type": "SUPPLIER_RESTOCK_SURGE",
                "title": "₹68,500 Supplier Payout Detected",
                "detail": "Paid to Metro Cash & Carry Wholesale 4 mins ago (3.2x normal weekday payout).",
                "badge": "Moment of Need",
                "imd_alert": None,
                "restock_amount_inr": 68500,
            },
            {
                "id": "monsoon_alert",
                "type": "IMD_WEATHER_ALERT",
                "title": "IMD Yellow Alert: Heavy Rain (Bellandur 560103)",
                "detail": "65mm+ rainfall forecast next 12 hrs; low-lying ground-floor drainage risk.",
                "badge": "Parametric Trigger",
                "imd_alert": "Heavy Rainfall Alert (65mm/12h) for Bengaluru South / Bellandur",
                "restock_amount_inr": 0,
            },
        ],
        "sample_image": "/static/assets/samples/kirana_shop.jpg",
        "sample_claim_image": "/static/assets/samples/kirana_water_damage.jpg",
        "sample_claim_note": "Kal raat baarish ka paani dukaan mein ghus gaya, neeche ke shelf ke chawal aur atta ke 18 bori kharab ho gaye aur Soundbox adapter bhi short ho gaya.",
        "masked_pii_preview": {
            "phone": "+91-98XXXXXX14",
            "upi_vpa": "paytmqr***@ptsbi",
            "settlement_band": "₹12k–₹18k/day (consented band only)",
        },
    },
    {
        "id": "pharmacy_mysuru",
        "merchant_name": "Lakshmi Medical & General Store",
        "owner_name": "Anitha Rao",
        "city": "Vijayanagar, Mysuru",
        "pincode": "570017",
        "language": "hi",
        "language_label": "Hindi + English",
        "soundbox_id": "SB-MYS-44109",
        "daily_avg_upi_inr": 22400,
        "active_days_30d": 30,
        "recent_events": [
            {
                "id": "cold_chain_risk",
                "type": "GRID_OUTAGE_RESTOCK",
                "title": "₹94,000 Pharma Distributor Payout + Feeder Maintenance",
                "detail": "Cold-chain insulin/vaccine stock replenished; BESCOM/CESC feeder outage scheduled 4 hrs.",
                "badge": "Cold-Chain Moment",
                "imd_alert": "Grid outage advisory 4h in Vijayanagar 570017",
                "restock_amount_inr": 94000,
            }
        ],
        "sample_image": "/static/assets/samples/pharmacy_shop.jpg",
        "sample_claim_image": "/static/assets/samples/kirana_water_damage.jpg",
        "sample_claim_note": "Power surge ke baad fridge compressor band ho gaya aur 28,000 ki cold-chain dawai kharab ho gayi.",
        "masked_pii_preview": {
            "phone": "+91-94XXXXXX82",
            "upi_vpa": "paytmqr***@ptaxis",
            "settlement_band": "₹20k–₹26k/day (consented band only)",
        },
    },
    {
        "id": "electronics_hubballi",
        "merchant_name": "Suresh Mobile & Accessories",
        "owner_name": "Suresh Kulkarni",
        "city": "Vidyanagar, Hubballi",
        "pincode": "580021",
        "language": "ta",
        "language_label": "Tamil + English",
        "soundbox_id": "SB-UBL-19204",
        "daily_avg_upi_inr": 31500,
        "active_days_30d": 28,
        "recent_events": [
            {
                "id": "festival_inventory",
                "type": "FESTIVAL_STOCK_SURGE",
                "title": "₹1,45,000 Festival Smartphone Stock-Up",
                "detail": "High-value display stock & 2 counter staff onboarded ahead of weekend sale.",
                "badge": "High-Value Stock",
                "imd_alert": None,
                "restock_amount_inr": 145000,
            }
        ],
        "sample_image": "/static/assets/samples/electronics_shop.jpg",
        "sample_claim_image": "/static/assets/samples/kirana_water_damage.jpg",
        "sample_claim_note": "Short circuit se glass counter aur 4 demo phones jal gaye, staff ke haath mein halka burn hua hai.",
        "masked_pii_preview": {
            "phone": "+91-97XXXXXX31",
            "upi_vpa": "paytmqr***@pthdfc",
            "settlement_band": "₹28k–₹35k/day (consented band only)",
        },
    },
]

IRDAI_PARTNER_CATALOG = {
    "broker_entity": "Paytm Insurance Broking Pvt. Ltd. (PIBPL)",
    "regulator": "IRDAI Corporate Agent / Broking Framework",
    "consent_framework": "DPDP Act 2023 Explicit Purpose-Bound Opt-In",
    "collection_rail": "Paytm for Business Daily Settlement Micro-Deduction / UPI AutoPay",
    "partners": [
        {
            "name": "Go Digit General Insurance",
            "product": "Digit My Business / Shopkeeper Package + GPA",
            "best_for": ["Kirana / Grocery", "Retail", "Electronics"],
        },
        {
            "name": "ICICI Lombard General Insurance",
            "product": "Bharat Sookshma Udyam Suraksha + Device & Parametric Rider",
            "best_for": ["Pharmacy / Medical", "Cold-Chain", "High-Value Stock"],
        },
        {
            "name": "Bajaj Allianz General Insurance",
            "product": "Shopkeeper's Package + Group Personal Accident",
            "best_for": ["General Retail", "Staff Liability"],
        },
    ],
}
