# Hotelino — Main Business Processes

## 1. Hotel Registration and Approval

**Objective:** Allow users to submit hotel registration requests and enable verified hotels to join the Hotelino platform.

**Actors:**
- Hotel Applicant
- System
- Super Admin

**Process Description:**

The applicant submits a hotel registration request along with the required information and documents. The system validates the submitted data and sends the request for administrative review. The Super Admin reviews the application and either approves it, rejects it, or requests additional information. Once approved, the system creates the hotel and grants the applicant an Owner membership. The hotel becomes available for booking only after completing the required setup and activation conditions.

## 2. Hotel Availability and Booking

**Objective:** Allow customers to select available room types and create hotel reservations.

**Actors:**
- Customer
- System
- Database

**Process Description:**

The customer selects a hotel, check-in date, check-out date, and the required room types and quantities. The system checks room availability for every night of the requested stay. If sufficient inventory exists, the system calculates the booking price and applies a valid discount if provided. Before creating the booking, the system revalidates the inventory and reserves the requested capacity atomically. A booking is then created with the Pending Payment status and a payment deadline.

## 3. Online Payment and Booking Confirmation

**Objective:** Process online payments and confirm successful reservations.

**Actors:**
- Customer
- System
- Payment Gateway

**Process Description:**

After creating a pending booking, the customer is redirected to the payment gateway. The gateway processes the payment and returns the transaction result. The system verifies the transaction directly with the gateway. If payment is successful and the booking is still valid, the booking status changes to Confirmed and a confirmation notification is sent. Failed or expired payments are handled through retry, cancellation, inventory release, or refund/reconciliation procedures when necessary.

## 4. Booking Cancellation and Refund

**Objective:** Handle booking cancellation requests, calculate refundable amounts, and release room inventory.

**Actors:**
- Customer
- System
- Hotel Manager (if required by the cancellation policy)
- Payment Gateway

**Process Description:**

The customer requests cancellation of a booking. The system checks the booking status and applicable cancellation policy. If cancellation is allowed, the system calculates the cancellation fee and refundable amount and requests customer confirmation. After confirmation, the booking is cancelled. If a refund is applicable, the system initiates a refund through the payment gateway. The reserved inventory is released, and the customer and hotel are notified.

## 5. Hotel Review and Rating

**Objective:** Allow customers to submit verified ratings and reviews after completing their hotel stays.

**Actors:**
- Customer
- System

**Process Description:**

After completing a stay, the customer opens the corresponding booking and submits a rating and optional comment. The system checks that the booking is eligible for a review and that no review has already been submitted for it. After validating the submitted information, the system saves the review and updates the hotel's rating statistics.
