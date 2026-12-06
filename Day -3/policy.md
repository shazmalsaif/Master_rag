# AcmeCloud SaaS Terms of Service and Refund Policy

**Last Updated:** October 15, 2026  
**Effective Date:** November 1, 2026

These Terms of Service ("Terms") govern your access to and use of the AcmeCloud platform, APIs, and related services ("Service") provided by AcmeCloud Inc. ("AcmeCloud," "we," or "us"). By registering for an account or using the Service, you agree to be bound by these Terms.

---

## 1. Account Registration and Security

### 1.1 Eligibility and Authority
You must be at least 18 years old and capable of forming a binding contract to use the Service. If you are entering into these Terms on behalf of a company or legal entity, you represent that you have the legal authority to bind that entity to these Terms.

### 1.2 Account Credentials and Access
You are responsible for maintaining the confidentiality of your login credentials, API keys, and access tokens. You agree to notify AcmeCloud immediately at security@https://example.com if you suspect any unauthorized access to or use of your account. AcmeCloud is not liable for any loss or damage arising from your failure to secure your credentials.

### 1.3 Acceptable Use Restrictions
You may not use the Service to:
* Transmit unlawful, defamatory, or infringing content.
* Reverse-engineer, decompile, or attempt to extract the source code of the platform.
* Circumvent rate limits, usage quotas, or authentication mechanisms.
* Conduct automated stress testing or penetration testing without prior written authorization from AcmeCloud.

---

## 2. Subscription Tiers, Billing, and Taxes

### 2.1 Billing Cycles and Auto-Renewal
Services are billed in advance on either a monthly or annual subscription basis ("Billing Cycle"), depending on the plan selected at checkout. Unless you cancel your subscription at least 24 hours prior to the end of the current Billing Cycle, your subscription will automatically renew under the exact same conditions and pricing tier.

### 2.2 Usage-Based Overages
Certain tiers include metered resources such as API requests, storage volume, and compute hours. If your usage exceeds your plan's included quota during a Billing Cycle, AcmeCloud will bill you for the overage at the standard rates published on our pricing page at the end of that Billing Cycle.

### 2.3 Payment Failures and Suspension
If an automatic payment fails, AcmeCloud will retry the charge up to three times over a 10-day grace period. If payment remains unresolved after 10 days, we reserve the right to downgrade your account to a read-only state or suspend access to the Service until the outstanding balance is settled.

### 2.4 Taxes and Withholdings
All fees are exclusive of applicable federal, state, local, or foreign taxes, levies, or duties. You are responsible for paying all taxes associated with your purchases, excluding taxes based solely on AcmeCloud's net income.

---

## 3. Refund and Cancellation Policy

### 3.1 Monthly Subscriptions
Monthly subscription fees are non-refundable. When you cancel a monthly plan, you will retain access to paid features until the end of your current monthly Billing Cycle, after which your account will revert to the free tier.

### 3.2 Annual Subscriptions (14-Day Money-Back Guarantee)
First-time subscribers to an annual plan are eligible for a full refund if they cancel their subscription and submit a written refund request within 14 calendar days of the initial purchase date. After the 14-day window expires, annual subscriptions are non-refundable, and no prorated refunds will be issued for unused months.

### 3.3 Overage Charges and Add-Ons
Metered overage fees, one-time setup charges, and third-party marketplace add-ons are strictly non-refundable once incurred or provisioned.

### 3.4 Service Outage Credits
If AcmeCloud fails to meet its 99.9% monthly uptime commitment as defined in our Service Level Agreement (SLA), eligible customers may request service credits applied toward future invoices. Service credits cannot be redeemed for cash or refunded to a payment method.

---

## 4. API Usage and Rate Limits

### 4.1 API Rate Limiting
To ensure platform stability, AcmeCloud enforces strict rate limits per API key:
* **Starter Tier:** 60 requests per minute (RPM)
* **Pro Tier:** 600 requests per minute (RPM)
* **Enterprise Tier:** 5,000 requests per minute (RPM)

Requests exceeding these thresholds will return an HTTP `429 Too Many Requests` status code. Repeatedly ignoring `429` responses without implementing exponential backoff may result in temporary IP blocking.

### 4.2 API Versioning and Deprecation
AcmeCloud maintains backward compatibility within major API versions. When a major version is scheduled for deprecation, AcmeCloud will provide at least six (6) months' advance notice via email and developer changelog announcements before sunsetting the endpoints.

---

## 5. Intellectual Property and Customer Data

### 5.1 Customer Data Ownership
You retain all ownership rights, title, and interest in and to any data, files, or content you upload or transmit through the Service ("Customer Data"). You grant AcmeCloud a limited, worldwide, royalty-free license to host, process, and display Customer Data solely as necessary to provide and maintain the Service.

### 5.2 Data Retention Upon Termination
Upon termination or cancellation of your account, AcmeCloud will retain your Customer Data in an inactive state for 30 calendar days, during which you may request a data export. After 30 days, all Customer Data will be permanently deleted from active databases and purged from encrypted backups within an additional 60 days.

---

## 6. Limitation of Liability and Indemnification

### 6.1 Disclaimer of Warranties
THE SERVICE IS PROVIDED ON AN "AS IS" AND "AS AVAILABLE" BASIS. ACMECLOUD DISCLAIMS ALL WARRANTIES, EXPRESS OR IMPLIED, INCLUDING IMPLIED WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NON-INFRINGEMENT.

### 6.2 Cap on Liability
TO THE MAXIMUM EXTENT PERMITTED BY LAW, ACMECLOUD'S TOTAL CUMULATIVE LIABILITY ARISING OUT OF OR RELATED TO THESE TERMS SHALL NOT EXCEED THE TOTAL AMOUNT PAID BY YOU TO ACMECLOUD IN THE TWELVE (12) MONTHS PRECEDING THE EVENT GIVING RISE TO THE CLAIM.

### 6.3 Governing Law
These Terms shall be governed by and construed in accordance with the laws of the State of Delaware, without regard to its conflict of law principles. Any disputes arising under these Terms shall be resolved exclusively in the state or federal courts located in Wilmington, Delaware.
