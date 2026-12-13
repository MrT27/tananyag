"use strict";

// Matek Kalendárium 2026
// Négy kiválasztott feladat JavaScript-megoldása.

console.log("3. feladat - Mérlegelés");

const manoPluszRenszarvas = 180;
const renszarvasPluszMikulas = 260;
const manoPluszMikulas = 140;

const harmanEgyutt =
  (manoPluszRenszarvas + renszarvasPluszMikulas + manoPluszMikulas) / 2;

const mikulas = harmanEgyutt - manoPluszRenszarvas;
const mano = harmanEgyutt - renszarvasPluszMikulas;
const renszarvas = harmanEgyutt - manoPluszMikulas;

console.log(`Hárman együtt: ${harmanEgyutt} kg`);
console.log(`Manó: ${mano} kg`);
console.log(`Mikulás: ${mikulas} kg`);
console.log(`Rénszarvas: ${renszarvas} kg`);


console.log("\n7. feladat - Rénszarvas-matek");

let osszesRenszarvas = 1;

// Minden rénszarvasnak egy orra és négy lába van.
while (osszesRenszarvas + 24 !== osszesRenszarvas * 4) {
  osszesRenszarvas++;
}

// Rudolf az egyetlen piros orrú rénszarvas.
const feketeOrru = osszesRenszarvas - 1;
console.log(`${feketeOrru} fekete orrú rénszarvas húzza a Mikulás szánját.`);


console.log("\n9. feladat - Csizmák az ablakban");

let bence = 1;

while (bence + (bence + 4) + bence * 2 !== 36) {
  bence++;
}

const dori = bence + 4;
const emma = bence * 2;

console.log(`Bence: ${bence} szaloncukor`);
console.log(`Dóri: ${dori} szaloncukor`);
console.log(`Emma: ${emma} szaloncukor`);


console.log("\n12. feladat - Luca-napi búza");

let elsoBuza = 2;
let masodikBuza = 5;
let napok = 1;

while (elsoBuza !== masodikBuza) {
  elsoBuza += 1.5;
  masodikBuza += 1;
  napok++;
}

console.log(`${napok}. napon lesznek ugyanolyan magasak.`);
