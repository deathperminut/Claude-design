---
name: frontend-design
description: Use when building any landing page, marketing site, UI component, or frontend interface. Trigger on "landing page", "diseña", "crea una página", "frontend", "componente", "UI", "hero section", or any visual frontend task. Always read the public frontend-design skill first, then apply the preferences and stack defined here on top.
---

# Frontend design — preferencias y stack

> Primero lee el skill público `frontend-design` para el proceso de diseño,
> principios visuales, tipografía y copy. Luego aplica todo lo que está aquí
> encima de eso.

---

## Dirección estética

Diseños **dinámicos, modernos y animados**. La animación no es decoración —
es parte de la experiencia. Cada página debe sentirse viva: elementos que
responden, transiciones que orientan, movimiento que comunica jerarquía.

### Lo que esto significa en la práctica

- **Scroll-driven animations** — elementos que entran, se revelan o transforman
  conforme el usuario baja. Usar `IntersectionObserver` o Framer Motion's
  `whileInView` para activarlos.
- **Micro-interacciones** — botones, cards y links responden al hover/focus con
  transiciones suaves (transform, scale, color). Nada es estático.
- **Transiciones de página** — si el proyecto usa React Router o Next.js,
  las rutas transicionan con fade o slide, nunca corte brusco.
- **Hero cinematográfico** — el hero tiene movimiento: gradientes animados,
  partículas, texto que aparece por letra o línea, o un elemento 3D ligero.
  Nunca una imagen estática con texto encima.
- **Glassmorphism y depth** — capas con blur, transparencia y sombras para
  crear profundidad. Fondos oscuros con acentos de luz (glow, gradient borders).

### Lo que se evita

- Animaciones simultáneas en todo — el movimiento tiene jerarquía, un elemento
  protagonista por sección.
- Animaciones que bloquean el contenido — el usuario no espera; el contenido
  aparece rápido y la animación lo acompaña.
- Diseños planos sin profundidad — siempre hay capas, sombras, o gradientes.
- Paletas apagadas o neutras sin acento — siempre hay un color eléctrico que
  define la identidad (cian, violeta, verde neón, naranja).

---

## Stack preferido

### React (landing pages, componentes aislados)
```
React + Vite
Tailwind CSS          — utilidades, spacing, responsive
Framer Motion         — animaciones declarativas, gestures, layout animations
lucide-react          — iconos
```

### Next.js (sitios con múltiples páginas, SEO importante)
```
Next.js App Router
Tailwind CSS
Framer Motion
lucide-react
```

### Librerías de animación — jerarquía de uso

1. **Framer Motion** — primera opción para todo. Componentes, gestures,
   scroll-driven, layout animations, page transitions.
2. **CSS animations / keyframes** — para loops ambientales simples (gradientes
   pulsantes, rotaciones, floats). Más performante que JS para efectos continuos.
3. **Three.js / React Three Fiber** — solo si el brief pide un elemento 3D
   protagonista. No usarlo por defecto.

---

## Estructura de una landing page

Secciones estándar — cada una con su animación de entrada:

```
1. Navbar          — fixed, blur backdrop, aparece con fade-down
2. Hero            — animación protagonista, headline por línea o letra
3. Social proof    — logos o números, fade-in escalonado
4. Features        — cards con stagger animation al hacer scroll
5. How it works    — pasos con scroll-driven reveal
6. Pricing         — highlight en el plan recomendado, hover en cards
7. CTA final       — contraste máximo, botón con pulse o glow
8. Footer          — minimal
```

No todas las secciones son obligatorias — adaptar al brief. El orden puede
cambiar según la narrativa del producto.

---

## Patrones de animación recurrentes

### Stagger de entrada (Framer Motion)
```jsx
const container = {
  hidden: {},
  show: {
    transition: { staggerChildren: 0.1 }
  }
};

const item = {
  hidden: { opacity: 0, y: 24 },
  show: { opacity: 1, y: 0, transition: { duration: 0.5, ease: "easeOut" } }
};

<motion.ul variants={container} initial="hidden" whileInView="show" viewport={{ once: true }}>
  {items.map(i => <motion.li key={i} variants={item}>{i}</motion.li>)}
</motion.ul>
```

### Gradient animado de fondo (CSS)
```css
@keyframes gradientShift {
  0%   { background-position: 0% 50%; }
  50%  { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

.hero-bg {
  background: linear-gradient(-45deg, #0f0f1a, #1a0533, #001a33, #0d1a00);
  background-size: 400% 400%;
  animation: gradientShift 12s ease infinite;
}
```

### Hover en cards con glow
```jsx
<motion.div
  className="rounded-xl border border-white/10 bg-white/5 p-6 backdrop-blur-sm"
  whileHover={{
    scale: 1.02,
    boxShadow: "0 0 30px rgba(139, 92, 246, 0.3)"
  }}
  transition={{ duration: 0.2 }}
>
```

### Texto que aparece por palabra
```jsx
const words = headline.split(" ");

<h1>
  {words.map((word, i) => (
    <motion.span
      key={i}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: i * 0.08, duration: 0.5 }}
      className="inline-block mr-2"
    >
      {word}
    </motion.span>
  ))}
</h1>
```

---

## Paleta base (oscura, siempre)

Fondo oscuro con un acento eléctrico. El acento cambia por proyecto pero
siempre hay uno definido.

```
Background:  #0a0a0f  (casi negro, tinte azul/violeta)
Surface:     #ffffff08 a #ffffff12  (glassmorphism)
Border:      #ffffff15 a #ffffff20
Text:        #f1f5f9  (casi blanco)
Muted:       #64748b
Accent:      definir por proyecto — ejemplos:
             Violeta eléctrico  #8b5cf6
             Cian               #06b6d4
             Verde neón         #22c55e
             Naranja            #f97316
```

---

## Accesibilidad con animación

- Siempre respetar `prefers-reduced-motion`:
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```
- En Framer Motion usar el hook `useReducedMotion()` para desactivar variantes.
- Contraste mínimo 4.5:1 texto sobre fondo, incluso con glassmorphism.
- Focus visible en todos los elementos interactivos.