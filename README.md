# AI Governance Platform: Risk Library Component (Day 4)

## Project Overview
[cite_start]This repository contains the Risk Library API component built using FastAPI and MongoDB. [cite_start]It acts as the centralized, structured data registry for defining, tracking, and retrieving operational vulnerabilities across enterprise AI deployment archetypes, specifically focused on Retrieval-Augmented Generation (RAG) and Autonomous Agents.

## Core Features
* [cite_start]**Pydantic Data Validation:** Enforces strict type compliance on fields including `id`, `name`, `description`, `category`, `severity`, `archetype`, `trust_attribute`, `created_at`, and `version`.
* [cite_start]**Granular Archetype Search:** Includes conditional lookup query filters to isolate risks by system architecture and impact severity.
* [cite_start]**Robust Error Handling:** Integrated status code validations (`400 Bad Request`, `404 Not Found`, `500 Internal Server Error`).

## Tech Stack
* [cite_start]**Framework:** FastAPI (Python 3.10+) [cite: 216, 230]
* [cite_start]**Database:** MongoDB (Containerized instance) [cite: 226, 230]
* [cite_start]**Data Validation:** Pydantic 

## How to Spin Up Locally
1. Ensure your containerized MongoDB database instance is active:
   ```bash
   docker run -d --name governance-mongo -p 27017:27017 mongo:latest