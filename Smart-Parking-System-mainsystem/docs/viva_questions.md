# Viva Questions and Answers

## 1. What is IBM Watson IoT Platform?
IBM Watson IoT Platform is a cloud service for connecting, managing, and securing IoT devices using MQTT and REST APIs.

## 2. How does MQTT work?
MQTT is a lightweight publish/subscribe messaging protocol. Devices publish messages to topics and subscribers receive them through a broker.

## 3. Why use Node-RED in IoT projects?
Node-RED enables visual flow-based programming for processing IoT data, connecting services, and building dashboards without heavy coding.

## 4. What is a parking slot sensor simulation?
It is a software module that generates random slot availability values to mimic real parking sensors.

## 5. How are MQTT topics structured in IBM Watson IoT?
IBM Watson IoT uses topics like `iot-2/evt/<event-type>/fmt/<format>` for device event publishing.

## 6. What does a Node-RED function node do?
A function node runs JavaScript code to modify messages or implement business logic within a flow.

## 7. Why is data publishing important in this system?
Publishing data streams current parking status to dashboards and backend systems for real-time monitoring.

## 8. What is the role of vehicle entry logic?
Vehicle entry logic assigns an available slot, records vehicle details, and updates parking occupancy.

## 9. What happens during vehicle exit processing?
The system releases the slot, calculates parking fees, updates records, and informs dashboards.

## 10. Why use a local MQTT broker for testing?
A local MQTT broker allows testing without IBM Cloud credentials or an Internet connection.

## 11. How is slot booking implemented?
Booking marks a slot as Reserved, stores booking metadata, and prevents random slot changes until canceled.

## 12. What is the difference between Available, Occupied, and Reserved?
Available means the slot can be assigned; Occupied means a vehicle is parked there; Reserved means the slot is booked but not yet occupied.

## 13. What are common IBM Cloud resources for this project?
IBM Cloud resources include Watson IoT Platform service and a Node-RED app or runtime instance.

## 14. How does Node-RED build a dashboard?
Node-RED Dashboard nodes create UI widgets for gauges, texts, charts, and button controls.

## 15. What does the `ibmiotf` Python library provide?
`ibmiotf` provides a client to connect and publish/subscribe to IBM Watson IoT Platform using device credentials.

## 16. How do you manage session state in Node-RED?
Session state is managed with context stores (flow or global context) and Node-RED dashboard nodes.

## 17. What is the importance of topic QoS in MQTT?
QoS controls delivery reliability: 0 (at most once), 1 (at least once), 2 (exactly once).

## 18. How can the system handle parking overflow?
It returns a "Parking Full" response when no available slots remain and can show gate closed status.

## 19. What is a Node-RED dashboard group?
A group organizes dashboard widgets in a tab section for layout and user navigation.

## 20. How does the Python script simulate time-based data?
It uses a loop with `time.sleep(5)` to update slot statuses and publish snapshots periodically.

## 21. Why use entry and exit counters?
Counters provide summary analytics on the number of vehicles processed and current occupancy.

## 22. How do you calculate parking fees in this project?
The fee is ₹20 for the first hour plus ₹10 for every additional hour or part thereof.

## 23. What is the purpose of `context.set` in Node-RED?
`context.set` stores data across messages so nodes can access shared state.

## 24. What is Cloudant and why is it optional?
Cloudant is an IBM-hosted NoSQL database. It's optional because Node-RED context storage can manage temporary state for simulation.

## 25. How do you export a Node-RED flow?
Use the Node-RED menu > Export > Clipboard to save flow JSON, which can be imported later.

## 26. What is an IBM Watson IoT device type?
A device type groups similar devices and defines the properties used for registration and connection.

## 27. Why is a unique device ID important?
Unique IDs prevent collisions and ensure each device's data goes into the correct IoT context.

## 28. How can booking status be shown in the dashboard?
Display the booking state with text nodes or colored indicators based on slot reservation data.

## 29. What is a flowchart used for in this project?
A flowchart visualizes the sequence from sensor simulation through cloud processing to dashboard display and booking actions.

## 30. How does this project support demo readiness?
It is fully functional with simulated sensors, MQTT integration, and Node-RED UI, requiring no physical hardware or device setup.
