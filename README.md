# Automated Fantasy Hockey Manager - RDBMS

A PostgreSQL-based data warehouse that stores and maintains all structured fantasy hockey and NHL data used across the Automated Fantasy Hockey Manager system.

---

## Overview

This repository provides the **data layer** of the Automated Fantasy Hockey Manager system.

It is responsible for collecting, storing, and maintaining all fantasy hockey and NHL data required by the Decision Engine and User Control Panel.

---

## Core Responsibilities

- Store all fantasy hockey data in a relational PostgreSQL database
- Maintain historical season player stats
- Stores NHL schedules
- Track fantasy league matchups scores
- Track fantasy ownership and fantasy leagues info
- Tracks recommended pickups and suggested lineups
- Provide a clean, structured data source for downstream systems

---

## Data Sources

All data is sourced from the Yahoo Fantasy Sports API and updated through automated Python ETL pipelines.

---

## ETL Pipeline

Data is updated nightly through an automated pipeline:

1. Extract data from Yahoo Fantasy Sports API  
2. Transform and clean raw API responses  
3. Load structured data into PostgreSQL  
4. Update existing records incrementally  

---

## Key Data Entities

- Players  
- Player Statistics  
- Fantasy Teams  
- Fantasy Rosters  
- NHL Teams  
- NHL Schedule  
- Matchups  
- Weekly Lineups  
- User Constraints (from Control Panel)

---

## Tech Stack

- PostgreSQL
- Python
- SQL
- Yahoo Fantasy Sports API

---

## How This Fits in the System

This is the **data layer** of the Automated Fantasy Hockey Manager system.

- The **Decision Engine** reads from this database to generate recommendations  
- The **User Control Panel** displays processed outputs to users  
- All system intelligence is derived from this data layer  

Together, it enables the full system loop:
**Data → Decisions → User Interface → Feedback → Data**