# Smart Parking System Project Documentation

## Abstract

This project demonstrates a Smart Parking System for smart cities using Python sensor simulation, MQTT communication, IBM Watson IoT Platform design patterns, and Node-RED dashboard visualization. It simulates parking slot sensors to manage slot availability, vehicle entry/exit, booking, and reporting.

## Introduction

Smart parking reduces congestion and improves driver experience by providing real-time slot availability and automated management. This project simulates an IoT parking system with a focus on cloud-based processing and dashboard interaction.

## Problem Statement

Urban areas face parking shortages, time loss searching for spaces, and inefficient slot management. A smart parking system solves these issues with real-time monitoring, booking, and control over vehicle movement.

## Objectives

- Detect available and occupied parking slots.
- Simulate parking sensors using Python random values.
- Transmit parking data over MQTT to the cloud.
- Process parking data in Node-RED.
- Display parking details on a dashboard.
- Enable booking and cancellation.
- Track vehicle entry and exit counts.
- Simulate automatic gate operations.
- Reduce search time and traffic congestion.

## Literature Survey

Existing systems use sensor arrays, cameras, or RFID to detect parked vehicles. Cloud platforms like IBM Watson IoT simplify device connectivity and dashboard creation. Node-RED provides a low-code environment to process MQTT data and build web dashboards.

## Existing System

Conventional parking relies on manual signage and attendants. Drivers spend time searching for spaces, causing traffic buildup. Data collection and analytics are limited.

## Proposed System

A cloud-enabled smart parking system with simulated sensors, MQTT-based communication, IBM Watson IoT Platform integration, and Node-RED dashboards. It provides slot status, booking management, and entry/exit tracking.

## System Architecture

- Python Sensor Simulation generates random slot values.
- MQTT sends events to IBM Watson IoT Platform or a local broker.
- Node-RED processes events and updates dashboard widgets.
- Users interact with booking, entry, and exit functions.

## Methodology

1. Design slot data models and status definitions.
2. Build a Python script for sensor simulation and MQTT publishing.
3. Define parking and booking logic.
4. Create a Node-RED flow for data processing and dashboard UI.
5. Test end-to-end simulations and dashboard updates.

## Implementation

The Python script creates 20 parking slots and simulates occupancy every 5 seconds. It handles:
- Vehicle entry and slot assignment.
- Vehicle exit and fee calculation.
- Slot booking and cancellation.

Node-RED imports MQTT events and updates gauge widgets, text nodes, and booking status information.

## Testing

Test cases cover:
- Entry when slots are available.
- Exit after the vehicle leaves.
- Booking and cancellation flows.
- Full occupancy and parking full condition.
- MQTT payload generation.

## Results

The system produces real-time parking summaries, tracks vehicles inside and outside, and displays bookings on a dashboard. The simulation demonstrates a complete smart parking workflow without physical hardware.

## Conclusion

This project proves that a smart parking system can be developed with simulated sensors, cloud messaging, and Node-RED dashboards. It is beginner-friendly and suitable for academic demonstrations.

## References

- IBM Watson IoT Platform documentation
- Node-RED documentation
- MQTT protocol guides
- Python standard library and paho-mqtt
