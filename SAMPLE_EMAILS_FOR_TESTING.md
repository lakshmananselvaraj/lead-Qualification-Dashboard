# Sample Emails for Testing Gmail Lead Capture

## 🔥 HOT LEAD Email Template (Score: 85-95)
**Send this email to test high-priority lead capture**

---

**Subject:** Demo Request - Construction Management Software for Enterprise Project

**Body:**
```
Hi Team,

My name is John Anderson, and I'm the Project Director at BuildMax Construction Inc.

We're currently managing 15 active construction projects and looking for a robust construction management SaaS solution to streamline our operations.

I'd like to schedule a demo of your platform as soon as possible. We're evaluating solutions this week and need to make a decision by next Monday.

Our requirements:
- Project Size: Large-scale commercial buildings
- Team Size: 50+ project managers and contractors
- Timeline: Immediate implementation needed
- Budget: Enterprise-level investment approved

Could you please provide:
1. Product demo this week
2. Pricing information for enterprise plans
3. Implementation timeline
4. Integration capabilities with our existing tools

Best regards,

John Anderson
Project Director
BuildMax Construction Inc.
Phone: +1 (555) 123-4567
Email: john.anderson@buildmax.com
Website: www.buildmax.com
```

**Expected Lead Score:** 85-95 (Hot Lead 🔥)
**Why:** Enterprise company, Director role, large project size, immediate timeline, demo request

---

## ⚡ WARM LEAD Email Template (Score: 65-75)
**Send this email to test medium-priority lead capture**

---

**Subject:** Inquiry about Construction Management Software

**Body:**
```
Hello,

I'm Sarah Mitchell, Operations Manager at Riverside Contractors LLC.

We're a mid-sized contracting company with 8 active projects currently underway. I came across your construction management platform and I'm interested in learning more about it.

We're planning to upgrade our project management system in the next quarter and would like to understand:
- Pricing options for mid-sized teams
- Key features for contractor workflows
- Training and support availability

Could you send me some information about your product?

Thanks,

Sarah Mitchell
Operations Manager
Riverside Contractors LLC
sarah.mitchell@riversidecontractors.com
Phone: (555) 987-6543
```

**Expected Lead Score:** 65-75 (Warm Lead ⚡)
**Why:** Contractor company, Manager role, medium project size, quarterly timeline, pricing inquiry

---

## ❄️ COLD LEAD Email Template (Score: 45-55)
**Send this email to test low-priority lead capture**

---

**Subject:** General Question

**Body:**
```
Hi,

I'm Mike Johnson, a small business owner running a local construction company.

I heard about construction management software and wanted to know more about what you offer. We have 2-3 small renovation projects at a time.

Do you have any information you could share?

Thanks,
Mike
mjohnson@gmail.com
```

**Expected Lead Score:** 45-55 (Cold Lead ❄️)
**Why:** Small business, owner role, small project size, no specific timeline, general inquiry

---

## 🎯 How to Test

### Step 1: Authorize Gmail (if not done)
1. Go to: http://localhost:8000/api/gmail/oauth/authorize
2. Complete OAuth flow
3. Verify success

### Step 2: Send Test Email
1. From your personal email (Gmail, Outlook, etc.)
2. Send to the Gmail account you authorized
3. Use one of the templates above
4. **Subject and Body are important** - include all contact details

### Step 3: Sync Emails
**Option A - Via API (Postman/Browser):**
```
POST http://localhost:8000/api/gmail/sync?hours_back=1
```

**Option B - Via Frontend:**
1. Open dashboard: http://localhost:3000
2. Find Gmail Integration card
3. Click "🔄 Sync Now"

**Option C - Run Python Script:**
```bash
python test_gmail_sync.py
```

### Step 4: Check Dashboard
1. Go to: http://localhost:3000
2. You should see new lead appear
3. Click on lead for full details
4. Check score and status

---

## 📊 Scoring Breakdown

### Hot Lead (80-100 points):
- ✅ Enterprise/Large company (+15)
- ✅ Director/C-Level role (+15)
- ✅ Large project size (+15)
- ✅ Immediate timeline (+15)
- ✅ Demo request (+20)
- ✅ Base score (50)

### Warm Lead (60-79 points):
- ✅ Contractor company (+10)
- ✅ Manager role (+10)
- ✅ Medium project size (+10)
- ✅ This quarter timeline (+10)
- ✅ Pricing inquiry (+15)
- ✅ Base score (50)

### Cold Lead (0-59 points):
- ✅ Owner (+8)
- ✅ Small project size (+5)
- ✅ No timeline (0)
- ✅ General inquiry (0)
- ✅ Base score (50)

---

## 🔍 What Gets Extracted

The system will automatically extract:
- **Name:** From email signature or body
- **Email:** Sender's email address
- **Phone:** Any phone number in format (555) 123-4567 or +1-555-123-4567
- **Company:** Company name from signature or email domain
- **Role:** Job title (Director, Manager, Owner, etc.)
- **Project Details:** Size, timeline, active projects
- **Intent:** Demo request, pricing inquiry, partnership, etc.

---

## 🎬 Quick Test Email (Copy & Paste)

**TO:** your-authorized-gmail@gmail.com
**SUBJECT:** Demo Request - Construction Project Management

**BODY:**
```
Hi,

I'm Alex Rivera, Senior Project Manager at Mega Contractors Inc.

We're managing 12 active construction projects and urgently need a better management solution. 

Can we schedule a demo this week? We need to implement something immediately.

Also, please send pricing for teams of 30-40 users.

Thanks!

Alex Rivera
Senior Project Manager
Mega Contractors Inc.
alex.rivera@megacontractors.com
(555) 234-5678
```

This should generate a **HOT LEAD** with score ~82! 🔥

---

## 💡 Tips for Best Results

1. **Include all contact info** in signature format
2. **Use business email domains** (not Gmail/Yahoo)
3. **Mention specific needs** (demo, pricing, timeline)
4. **Include urgency keywords** (immediately, ASAP, this week)
5. **Specify company type** (enterprise, contractor, etc.)
6. **Add project details** (size, count, budget)

---

## 🐛 Troubleshooting

**No lead created?**
- Check backend logs for errors
- Verify Gmail sync completed successfully
- Make sure email has lead intent keywords
- Check if email was marked as spam/promotional

**Low score?**
- Add more contact details
- Include company and role information
- Mention project size and timeline
- Add buying signals (demo, pricing, implementation)

**Email not synced?**
- Verify OAuth authorization is valid
- Check Gmail API is enabled
- Ensure email is in INBOX (not spam)
- Try with `hours_back=24` parameter
