# Smart Parking Management System - Specification

## 1. Project Overview

**Project Name:** Smart Parking Management System for Hubli & Dharwad  
**Project Type:** Web Application (Python Flask + HTML/CSS/JS)  
**Core Functionality:** A parking management system that allows users to find, book, and manage parking slots in Hubli and Dharwad cities.  
**Target Users:** Vehicle owners looking for parking spaces in Hubli-Dharwad region

---

## 2. UI/UX Specification

### Layout Structure

**Header:**
- Logo (Smart Parking HD)
- Navigation: Home | Find Parking | My Bookings | About
- City selector (Hubli/Dharwad toggle)

**Hero Section:**
- Main headline with city name
- Search bar for location/parking spot
- Quick stats (Available spots, Total slots)

**Parking Locations Grid:**
- Card-based layout for each parking area
- Shows: Name, Address, Available slots, Price/hour, Distance

**Footer:**
- Contact info, Quick links, Social media

### Visual Design

**Color Palette:**
- Primary: #1E3A5F (Deep Navy Blue)
- Secondary: #FF6B35 (Vibrant Orange)
- Accent: #00D9A5 (Mint Green - for available)
- Background: #F8F9FA (Light Gray)
- Card Background: #FFFFFF
- Text Primary: #2D3436
- Text Secondary: #636E72
- Error: #E74C3C
- Success: #27AE60

**Typography:**
- Headings: 'Poppins', sans-serif (Bold)
- Body: 'Open Sans', sans-serif
- H1: 36px, H2: 28px, H3: 22px, Body: 16px

**Spacing:**
- Section padding: 60px vertical
- Card padding: 24px
- Grid gap: 24px

**Visual Effects:**
- Card shadow: 0 4px 20px rgba(0,0,0,0.08)
- Hover: translateY(-5px) with shadow increase
- Transitions: 0.3s ease

### Components

**Parking Card:**
- Image placeholder
- Location name
- Address
- Available/Total slots badge
- Price per hour
- "Book Now" button
- Rating stars

**Booking Modal:**
- Vehicle number input
- Date/Time pickers
- Duration selector
- Confirm/Cancel buttons

**City Toggle:**
- Two-button toggle (Hubli | Dharwad)
- Active state highlight

---

## 3. Functionality Specification

### Core Features

1. **City Selection**
   - Toggle between Hubli and Dharwad
   - Filter parking spots by selected city

2. **Parking Location Display**
   - Show all parking locations for selected city
   - Display availability status (Available/Few Left/Full)
   - Show pricing

3. **Search & Filter**
   - Search by location name
   - Filter by price range
   - Sort by: Nearest, Cheapest, Most Available

4. **Booking System**
   - Select parking slot
   - Enter vehicle details
   - Select date, time, and duration
   - Calculate total price
   - Confirm booking

5. **My Bookings**
   - View active bookings
   - View booking history
   - Cancel booking option

6. **Availability Tracking**
   - Real-time slot availability
   - Color-coded status (Green/Yellow/Red)

### Parking Locations (Hubli & Dharwad)

**Hubli Locations:**
1. City Center Mall Parking
2. Railway Station Parking
3. Bus Stand Parking
4. Market Road Parking
5. Hospital Area Parking
6. University Campus Parking

**Dharwad Locations:**
1. Dharwad Bus Stand Parking
2. Karnataka University Parking
3. Market Square Parking
4. Court Area Parking
5. Medical College Parking
6. Old Dharwad Parking

### User Interactions

- Click city toggle → Filter locations
- Click "Book Now" → Open booking modal
- Submit booking → Show confirmation
- View "My Bookings" → See booking list

---

## 4. Acceptance Criteria

1. ✅ Application loads without errors
2. ✅ City toggle switches between Hubli and Dharwad
3. ✅ All 12 parking locations display correctly
4. ✅ Booking modal opens and accepts input
5. ✅ Booking confirmation shows after submission
6. ✅ My Bookings page shows booked slots
7. ✅ Responsive design works on mobile
8. ✅ Color scheme matches specification
9. ✅ All interactive elements have hover states