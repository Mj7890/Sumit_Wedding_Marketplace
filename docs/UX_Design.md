# Wedding Marketplace — Comprehensive UI/UX Design System Guide
**Styles Catalog:** 10 Modern Design Aesthetics for Wedding Stationery & Digital Invitations  
**File Location:** `docs/UX_Design.md`  

---

## Overview

This guide establishes the technical specifications, CSS implementation recipes, and application contexts for all 10 distinct UI/UX design paradigms within the **Arts By Graphic** wedding card marketplace and digital video studio.

---

## 1. Skeuomorphism (Tactile Physical Paper & Gold Foil)

### Concept & Wedding Context
Emulates the tactile, organic feel of physical handmade cotton wedding paper, metallic hot-stamped gold foil typography, and embossed wax seals. Ideal for traditional heritage stationery, Rajputana Royal cards, and formal Indian wedding invitations.

### Visual Hallmarks
- Heavy, tactile paper stock with subtle fiber grain.
- Embossed / debossed gold leaf hot stamping with highlights and cast shadows.
- Multi-layer drop shadows simulating physical card elevation on a velvet or wooden tabletop.
- Wax stamp badge seals (`3D sealed wax with insignia`).

### Technical CSS Recipe
```css
/* Physical Heavy Paper Card */
.skeuo-card {
  background: linear-gradient(135deg, #fdfbf7 0%, #f4ede1 100%);
  border: 1px solid #e2d7c5;
  box-shadow: 
    0 1px 3px rgba(0, 0, 0, 0.05),
    0 10px 25px rgba(59, 42, 42, 0.12),
    0 25px 50px rgba(59, 42, 42, 0.18),
    inset 0 0 40px rgba(184, 147, 90, 0.06);
  border-radius: 4px;
  position: relative;
}

/* Embossed Metallic Gold Foil Text */
.skeuo-gold-foil {
  background: linear-gradient(180deg, #ffe6a3 0%, #d4af37 40%, #aa771c 80%, #80500e 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0px 1px 1px rgba(255, 255, 255, 0.8))
          drop-shadow(0px -1px 1px rgba(0, 0, 0, 0.4));
  font-family: 'Cormorant Garamond', serif;
  font-weight: 700;
}

/* Red Wax Seal Badge */
.skeuo-wax-seal {
  width: 50px; height: 50px; border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #b91c1c 0%, #7f1d1d 70%, #450a0a 100%);
  box-shadow: 
    inset 0 2px 4px rgba(255, 255, 255, 0.4),
    inset 0 -3px 6px rgba(0, 0, 0, 0.6),
    0 6px 16px rgba(0, 0, 0, 0.35);
  display: flex; align-items: center; justify-content: center;
  color: #fef08a; font-size: 1.2rem;
}
```

---

## 2. Neumorphism ("Soft UI" Extruded Surfaces)

### Concept & Wedding Context
Creates soft, continuous extruded forms that appear to emerge seamlessly from the background substrate using dual directional lighting (top-left key light, bottom-right ambient shadow). Ideal for tactile buttons, toggles, quantity counters, and filter panels.

### Visual Hallmarks
- Soft clay-like background and element blending (identical base color).
- Extruded raised state for cards and clickable buttons.
- Inset debossed pressed state for inputs, active toggles, and sliders.

### Technical CSS Recipe
```css
:root {
  --neu-bg: #f0e9df;
  --neu-shadow-dark: #ccbeaa;
  --neu-shadow-light: #ffffff;
}

/* Raised Extruded Neumorphic Card / Button */
.neu-raised {
  background: var(--neu-bg);
  border-radius: 16px;
  box-shadow: 
    8px 8px 18px var(--neu-shadow-dark),
    -8px -8px 18px var(--neu-shadow-light);
  border: none;
  transition: all 0.25s ease;
}

/* Inset Debossed Input / Active Pressed State */
.neu-inset {
  background: var(--neu-bg);
  border-radius: 12px;
  box-shadow: 
    inset 5px 5px 10px var(--neu-shadow-dark),
    inset -5px -5px 10px var(--neu-shadow-light);
  border: none;
  outline: none;
}
```

---

## 3. Glassmorphism (Frosted Glass & Iridescence)

### Concept & Wedding Context
Simulates floating translucent frosted glass sheets over vibrant, atmospheric backgrounds. Highly aesthetic for video studio inspector sidebars, modal dialogues, floating filters, and modern luxury evening wedding invitations.

### Visual Hallmarks
- Heavy backdrop blur filter (`backdrop-filter: blur(16px-24px)`).
- Semi-transparent background opacity (`rgba(255, 255, 255, 0.08 - 0.2)`).
- Crisp specular highlight border (`1px solid rgba(255, 255, 255, 0.2)`).
- Colorful bokeh gradient background beneath.

### Technical CSS Recipe
```css
.glass-panel {
  background: rgba(255, 255, 255, 0.12);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.25);
  box-shadow: 
    0 20px 50px rgba(0, 0, 0, 0.25),
    inset 0 1px 0 rgba(255, 255, 255, 0.35);
  border-radius: 16px;
}
```

---

## 4. Claymorphism (Inflated 3D Friendly Forms)

### Concept & Wedding Context
A playful evolution of neumorphism and 3D illustration with smooth, puffy rounded geometry, double inner shadows, and soft ambient drop shadows. Best suited for interactive celebratory features, anniversary invitations, and couple caricatures.

### Visual Hallmarks
- Heavy border radiuses (`24px - 40px`).
- Inset light reflections creating an inflated cushion / balloon effect.
- Cheerful pastel tones with soft depth.

### Technical CSS Recipe
```css
.clay-card {
  background: #fbf7f0;
  border-radius: 28px;
  box-shadow: 
    12px 16px 28px rgba(184, 147, 90, 0.2),
    inset -8px -8px 14px rgba(0, 0, 0, 0.08),
    inset 8px 8px 14px rgba(255, 255, 255, 0.9);
  border: 2px solid rgba(255, 255, 255, 0.7);
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.clay-card:hover {
  transform: translateY(-4px) scale(1.02);
}
```

---

## 5. Neo-Brutalism (Bold High-Contrast High-Fashion)

### Concept & Wedding Context
Raw, confident, and unapologetic design inspired by modernist graphic design and high-fashion editorial invitations. Features thick black outlines, stark unblurred hard drop shadows, high contrast, and bold oversized typography.

### Visual Hallmarks
- Thick solid black borders (`2px - 4px solid #000`).
- Hard unblurred offset drop shadows (`box-shadow: 5px 5px 0px #000`).
- Vibrant background accents (Canary Yellow, Coral, Electric Cyan, Lavender).
- Sharp, bold typography with uppercase tracking.

### Technical CSS Recipe
```css
.brutal-card {
  background: #ffffff;
  border: 3px solid #111111;
  box-shadow: 6px 6px 0px #111111;
  border-radius: 0px;
  padding: 1.5rem;
  transition: all 0.15s ease;
}
.brutal-card:hover {
  transform: translate(-2px, -2px);
  box-shadow: 8px 8px 0px #111111;
}
.brutal-btn {
  background: #facc15; /* High-contrast gold */
  border: 2.5px solid #000;
  box-shadow: 4px 4px 0px #000;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  padding: 0.75rem 1.6rem;
  cursor: pointer;
}
.brutal-btn:active {
  transform: translate(2px, 2px);
  box-shadow: 2px 2px 0px #000;
}
```

---

## 6. Minimalism (Refined Modern Luxury)

### Concept & Wedding Context
"Less is more" luxury stationery. Prioritizes generous whitespace, exquisite Cormorant Garamond typography, hairline dividers, and muted neutral color palettes. Perfect for contemporary high-end urban weddings.

### Visual Hallmarks
- Expansive generous padding and breathing room.
- Ultra-thin borders (`1px solid rgba(0, 0, 0, 0.08)`).
- Subdued monochromatic or ivory/stone palettes.
- Absence of decorative clutter; typographic hierarchy conveys elegance.

### Technical CSS Recipe
```css
.minimal-card {
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.06);
  padding: 3rem 2.5rem;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.03);
  text-align: center;
}
.minimal-divider {
  width: 40px; height: 1px;
  background: rgba(0, 0, 0, 0.2);
  margin: 1.5rem auto;
}
```

---

## 7. Maximalism / Indian Royal Opulence

### Concept & Wedding Context
Celebrates the rich grandeur of Indian weddings (Mughal, Rajputana, South Indian Temple weddings). Embraces saturated jewel tones (Crimson, Royal Navy, Emerald, Imperial Gold), intricate filigree borders, mandala emblems, and ornate flourishes.

### Visual Hallmarks
- Deep jewel-tone velvet gradients.
- Intricate floral and mandala corner ornaments.
- Elaborate double gold borders with auspicious symbols (`卐`, `ॐ`, `⚜`, `❦`).
- Rich multi-layered gold gradients.

### Technical CSS Recipe
```css
.maximal-card {
  background: radial-gradient(ellipse at 50% 30%, #3d0d1e 0%, #1a040b 70%, #0d0105 100%);
  border: 2px solid #d4af37;
  outline: 6px solid #1a040b;
  outline-offset: -12px;
  box-shadow: 
    0 0 30px rgba(212, 175, 55, 0.25),
    0 25px 60px rgba(0, 0, 0, 0.8);
  padding: 3rem;
  position: relative;
}
.maximal-corner-ornament {
  position: absolute; font-size: 1.8rem; color: #d4af37;
  opacity: 0.85;
}
```

---

## 8. Liquid Glass (Refractive Fluid Glassmorphism)

### Concept & Wedding Context
Advanced dynamic glass with iridescent border gradients, chromatic refraction, and fluid motion. Provides a mesmerizing, ultra-modern luxury feel for digital wedding invitations and interactive video studios.

### Visual Hallmarks
- Fluid animated background shimmer.
- Multi-stop iridescent border gradient (`pink, cyan, gold, amber`).
- Deep interior lighting and optical refraction.

### Technical CSS Recipe
```css
.liquid-glass {
  background: linear-gradient(135deg, rgba(255,255,255,0.15), rgba(255,255,255,0.02));
  backdrop-filter: blur(25px) brightness(1.1);
  border: 1.5px solid transparent;
  border-image: linear-gradient(135deg, #f0d080, #ec4899, #38bdf8, #f0d080) 1;
  box-shadow: 
    0 30px 60px rgba(0, 0, 0, 0.4),
    inset 0 1px 1px rgba(255, 255, 255, 0.6);
  border-radius: 20px;
}
```

---

## 9. Bento Grid (Modular Information Architecture)

### Concept & Wedding Context
Inspired by Japanese bento boxes and modern Apple product marketing. Breaks down wedding information (Bride & Groom story, ceremony timeline, venue map, RSVP button, photo gallery) into clean, rounded, asymmetric modular cards.

### Visual Hallmarks
- Asymmetric CSS Grid layout (`grid-template-columns: repeat(4, 1fr)`).
- Unified corner radiuses (`16px - 24px`) across all grid tiles.
- Content-driven tile weights (large hero tile, compact stat tiles, horizontal banner tile).

### Technical CSS Recipe
```css
.bento-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1.2rem;
  max-width: 1100px;
  margin: 0 auto;
}
.bento-tile-large { grid-column: span 2; grid-row: span 2; }
.bento-tile-wide  { grid-column: span 2; }
.bento-tile-tall  { grid-row: span 2; }
.bento-tile {
  background: #ffffff;
  border-radius: 20px;
  padding: 1.8rem;
  border: 1px solid rgba(59, 42, 42, 0.08);
  box-shadow: 0 4px 20px rgba(59, 42, 42, 0.05);
}
```

---

## 10. Spatial UI (VisionOS Layered Depth & Elevation)

### Concept & Wedding Context
Simulates next-generation spatial computing interfaces (inspired by Apple VisionOS). Uses 3D perspective, z-axis parallax elevation on hover, luminous edge specular highlights, and ambient light tracking.

### Visual Hallmarks
- CSS 3D perspective container (`perspective: 1000px`).
- Dynamic hover elevation on the Z-axis (`transform: translateZ(30px) rotateX(...)`).
- Luminous specular edge highlights reacting to cursor coordinates.

### Technical CSS Recipe
```css
.spatial-container {
  perspective: 1200px;
  transform-style: preserve-3d;
}
.spatial-card {
  transform: translateZ(0);
  transition: transform 0.4s cubic-bezier(0.23, 1, 0.32, 1), box-shadow 0.4s ease;
  background: rgba(26, 26, 40, 0.85);
  backdrop-filter: blur(24px);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 20px;
}
.spatial-card:hover {
  transform: translateZ(40px) translateY(-8px) rotateX(4deg);
  box-shadow: 
    0 30px 70px rgba(0, 0, 0, 0.6),
    0 0 40px rgba(200, 150, 46, 0.3);
}
```

---

## Style Comparison & Implementation Matrix

| Design Style | Key Feeling | Best Used For in Wedding Platform | Primary CSS Technique |
| :--- | :--- | :--- | :--- |
| **Skeuomorphism** | Authentic, Traditional, Precious | Physical Card detail, Wax seals, Dhananjay Print Form | Multi-layer shadows, texture gradient, foil drop-shadow |
| **Neumorphism** | Soft, Tactile, Modern | Customizer buttons, Quantity steppers, Filter switches | Extruded dual-direction shadow (`light & dark`) |
| **Glassmorphism** | Airy, Luxurious, Translucent | Video Studio Inspector, Modals, Navbar dropdowns | `backdrop-filter: blur()`, specular highlight border |
| **Claymorphism** | Friendly, 3D, Celebratory | Couple Cutout badges, Save Draft buttons, RSVP pills | Big border radius, inner light highlight, soft shadow |
| **Neo-Brutalism** | Trendy, Bold, High-Fashion | Modern Cocktail Party / Sangeet Invitations, Bold CTAs | `3px solid #000`, `6px 6px 0px #000` hard shadow |
| **Minimalism** | Elegant, Understated, Pure | High-end Contemporary Stationery, Order Invoices | Generous whitespace, hairline dividers, typography |
| **Maximalism** | Grand, Regal, Opulent | Royal Rajputana, Mughal, South Indian Temple Cards | Jewel velvet gradients, gold filigree, ornate corner motifs |
| **Liquid Glass** | Fluid, Refractive, Hypnotic | Video Studio Canvas frame, VIP Digital Invitations | Iridescent animated gradient border, optical refraction |
| **Bento Grid** | Organized, Modular, Story-driven | Wedding Itinerary, Couple Storyboard, Dashboard | Asymmetric CSS Grid tiles with unified radius |
| **Spatial UI** | Futuristic, Immersive, Floating | 3D Coverflow Hero, 3D Card previewer, VisionOS modal | `perspective`, `translateZ`, reactive hover transforms |
