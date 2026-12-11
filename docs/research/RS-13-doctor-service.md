# RS-13: Doctor service (light research for Sprint 5)

**Status:** light research, done during the unattended run on 10 December 2026. Anything marked **PROVISIONAL** is weakly sourced and needs the owner to check it before launch. This is not legal advice.

## 1. Own booking or a partner
MASTER_PLAN decision 4 is to build our own lightweight booking first, so the skin result travels with the booking. These Bangladeshi platforms already offer paid video consultations, with a fee set per doctor:
- [DocTime](https://doctime.com.bd): doctor profiles have a fee field and instant-consultation hours.
- [Sasthyaseba](https://sasthyaseba.com/video-call-with-doctor): lists dermatologists by availability.
- [MedEasy](https://medeasy.health/doctors/dr-afrid-jahan-dermatologist): book a slot, pay online, then a video call.

Partnering stays an option for later (BZ-c). Nothing here changes the plan.

## 2. Fees
- One public listing shows a dermatologist video consultation at **৳300** ([MedEasy](https://medeasy.health/doctors/dr-afrid-jahan-dermatologist)).
- The DocTime and Sasthyaseba amounts didn't show in search results; they are set per doctor.
- **PROVISIONAL:** fees are set per doctor in the admin, as a whole number of taka from ৳100 to ৳10,000. There is no default fee.
- The platform share (BZ-c) is not modelled. The patient pays the full fee to the business bKash number (Stage A), and the owner settles with the doctor offline.

## 3. BMDC verification
- BM&DC has a public registration search at [bmdc.org.bd/view-mats](https://www.bmdc.org.bd/view-mats). It is protected by a captcha, so we **can't and shouldn't automate it**.
- The owner checks each number by hand before ticking `verified` in the admin, as the run file says.
- Unverified doctors are never listed and can't be booked.
- **PROVISIONAL:** the format check is digits only, 1 to 6 long, optionally with an "A-" prefix. It is loose on purpose; the owner's manual check is the real control.

## 4. Video: Jitsi or Meet
- **meet.jit.si:** free, and a link can be generated with no API. Since 24 August 2023 the public service needs a sign-in (Google, GitHub or Facebook) to **open** a room ([Jitsi blog](https://jitsi.org/blog/authentication-on-meet-jit-si/)). Later reports say the first person to join, the moderator, must sign in, and guests can then join ([TechRadar](https://techradar.com/computing/cyber-security/privacy-first-app-jitsi-meet-ditches-anonymityheres-why)).
  - So the **doctor joins first and signs in**, and the patient joins as a guest. This is in the doctor's dashboard copy.
  - A self-hosted Jitsi would remove the sign-in, but that is ops work and out of scope.
- **Google Meet or another pasted link:** the doctor makes the meeting in their own account and pastes the link. We only accept `https://` links.
- **PROVISIONAL:** the default is a Jitsi room name of 32 random hex characters (128 bits), which can't be guessed. The doctor can replace it with a pasted link.

## 5. Notes and prescription practice
- The notes are the doctor's **advice and recommendations** after the consultation. They are saved to the patient's account and shown to the patient.
- We do **not** issue prescriptions or prescription documents. Prescribing online and e-prescription rules in Bangladesh are a **legal call**, so they are out of scope and an open question for the owner and the lawyer.
- Doctor routine changes (DR-6) are product and step changes inside our routine. They are logged and shown as "changed by Dr. X".

## Open questions for the owner
1. 🟨 The platform share of the fee (BZ-c), and how doctors are paid.
2. 🟨 Online prescribing and e-prescription rules in Bangladesh (legal).
3. Self-host Jitsi later, to avoid the moderator sign-in?
4. The cancellation and refund policy. The code lets a patient cancel any time before the slot. Refunds are handled by the owner by hand, outside the app.
