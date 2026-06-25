# Smart Parking System Test Cases

## 1. Vehicle Entry When Slot Available
- Input: Vehicle MH07AB1234 enters.
- Expected: Slot assigned and status becomes Occupied.

## 2. Vehicle Entry When Parking Full
- Input: Attempt entry after all slots occupied.
- Expected: Message "Parking Full".

## 3. Vehicle Exit With Valid Vehicle
- Input: Vehicle MH07AB1234 exits.
- Expected: Slot released and fee calculated.

## 4. Vehicle Exit For Non-Existing Vehicle
- Input: Exit request for unknown vehicle.
- Expected: Error "Vehicle not found or already exited."

## 5. Book Available Slot
- Input: Book slot A5 for MH07AB1234.
- Expected: Booking successful and slot becomes Reserved.

## 6. Book Already Occupied Slot
- Input: Book occupied slot A3.
- Expected: Error "Slot is not available for booking."

## 7. Cancel Existing Booking
- Input: Cancel booking for slot A5.
- Expected: Slot becomes Available.

## 8. Cancel Non-Existing Booking
- Input: Cancel booking for A8 with no booking.
- Expected: Error "No booking exists for this slot."

## 9. Gate Open Logic Simulation
- Input: Check gate status when slot available.
- Expected: Gate is OPEN.

## 10. Gate Close Logic Simulation
- Input: Check gate status when parking full.
- Expected: Gate is CLOSE.

## 11. MQTT Event Publishing
- Input: Sensor snapshot event.
- Expected: JSON payload published to MQTT topic.

## 12. Slot Status Randomization
- Input: Run sensor simulation for multiple cycles.
- Expected: Slot statuses change between Available and Occupied.

## 13. Current Vehicle Count Calculation
- Input: 5 entries and 2 exits.
- Expected: Current Vehicles = 3.

## 14. Fee Calculation For 1 Hour
- Input: Vehicle exits after 45 minutes.
- Expected: Fee ₹20.

## 15. Fee Calculation For 3 Hours
- Input: Vehicle exits after 3 hours 10 minutes.
- Expected: Fee ₹40.

## 16. Reserved Slot Should Not Be Randomized
- Input: Booking creates Reserved status.
- Expected: Reserved slot remains reserved until canceled.

## 17. Dashboard Total Slots Display
- Input: Node-RED receives summary payload.
- Expected: Total slots display shows 20.

## 18. Dashboard Occupied Slots Display
- Input: Payload indicates 12 occupied.
- Expected: Occupied gauge updates to 12.

## 19. Dashboard Available Slots Display
- Input: Payload indicates 8 available.
- Expected: Available gauge updates to 8.

## 20. Daily Report Data Update
- Input: Several entries and exits in one day.
- Expected: Report shows counts and revenue values.
