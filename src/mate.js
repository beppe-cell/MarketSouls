// Lunghezza di un vettore. Math.hypot e' molto piu' lento e a ogni chiamata lascia memoria da raccogliere: chiamato migliaia di volte per quadro si sentiva.
export const ipo = (a, b, c = 0, d = 0) => Math.sqrt(a * a + b * b + c * c + d * d);
