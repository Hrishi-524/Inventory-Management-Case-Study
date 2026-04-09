# StockFlow Case Study

This repository contains the implementation for the low-stock alert API as part of the Bynry Backend Engineering Intern case study.

## Features
- Identifies low-stock products per warehouse
- Considers recent sales activity (last 30 days)
- Calculates estimated days until stockout
- Includes supplier information for reordering

## Assumptions
- Recent sales defined as last 30 days
- Low stock threshold stored per product
- Each product has at least one supplier

## Note
This is a simplified implementation focusing on business logic and query design rather than full production setup.