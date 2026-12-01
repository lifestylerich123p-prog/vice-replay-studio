# Draft: "Worth it / Not needed" + compatibility FAQ for /gear/ and /es/equipo/ (Dec 1, 2026)

**Status: DRAFT, not published.** No page, JSON or builder file was changed. The main chat places it in the next site
build: the /gear/ page and the ES_GEAR block in tools/site_guides.py. Licensing hold: this is an update to existing
affiliate pages that already use our own illustrations (content/legal.md audit). It adds no official images.

Rules applied:
- Facts only, each answer cites its source and read date.
- Amazon first. Razer is always "Razer US store (home page)", and only on these two pages (site/affiliates.json
  `allowed_pages`).
- No prices, no stock counts, no star ratings.
- "Not tested by us".
- No "best" without a reason.
- Disclosure before the first link of the block.

Link placeholders (the builder makes the real links; never hand-build a tracking URL):
- `{amazon:ASIN}` = `https://www.amazon.com/dp/ASIN`, tagged by studio.affiliate, `rel="sponsored nofollow noopener"`.
- `{razer}` = the tracking_url in site/affiliates.json. It renders only while the Razer gate passes
  (`python -m studio.affiliate status` today: PASS).

Every ASIN below was verified on an untagged amazon.com page, shipped and sold by Amazon.com:
- B0BHJGV9WR: Dec 1 12:34 UTC (amazon-requirements.md).
- The others: Dec 1 01:30-01:32 UTC (merchant-comparison.md).
- **Not used:**
  - WD_BLACK SN850P B0C47ZX1WB: no featured offer at two checks.
  - DualSense B0FY6X2XXY: used offer.
  - GTA VI DualSense White B0HHNZFXL5: no featured offer.
  - Sony charging station B08FC6Y4VG: no Amazon.com offer.
  - Capture cards: no model verified.

Demand behind the questions: Google and YouTube autocomplete, Dec 1
(content/research/2026-12-01/gear-autocomplete-2026-12-01.json). This is suggestion data only, not search volume.

| FAQ | Autocomplete it answers (EN / ES) |
|---|---|
| 1 | "what do i need for gta 6", "what storage do i need for gta 6" / "que necesito para jugar gta 6" |
| 2 | "does gta 6 require ssd", "gta 6 ssd requirements ps5" / "gta 6 ssd" |
| 3 | "gta 6 ssd ps5", "ps5 pro setup for gta 6" / same |
| 4 | "gta 6 controller ps5 / black / white / where to buy", "is dualsense edge worth it for gta 6" / "control para gta 6", "gta 6 control ps5 negro / blanco / amazon / mexico" |
| 5 | "best headset for gta 6 on ps5 / xbox" / none ("audífonos para gta 6" had **no** suggestions; kept for parity because the compatibility facts help) |
| 6 | "ps5 pro for gta 6 or regular ps5", "gta 6 60 fps ps5 pro" / "gta 6 para ps5 o ps5 pro", "gta 6 60 fps ps5 pro" |

---

## ENGLISH (/gear/)

### What's worth buying for GTA 6 (and what isn't)

<small>As an Amazon Associate I earn from qualifying purchases. Vice Replay may also earn a commission from qualifying
purchases through our Razer link. This does not increase your purchase price. We haven't tested these products: the
details come from the console and product makers.</small>

**Worth it, if it fixes a problem you have**

- **Storage, if your console is full.** PlayStation says to clear at least 212 GB on a PS5 for GTA 6. Try the
  [free ways to make room](/guides/gta-6-storage/) first.
  - **PS5 or PS5 Pro:** the extra storage that plays PS5 games is an internal M.2 NVMe SSD (PCIe Gen4) with a heatsink,
    250 GB to 8 TB (PlayStation Support).
    - On Amazon: [Samsung 990 PRO with Heatsink, 1 TB]({amazon:B0BHJGV9WR}). Samsung lists it as PS5 compatible.
  - **Xbox Series X|S:** a Storage Expansion Card for Xbox Series X|S is the only add-on storage that plays Series X|S
    games (Xbox Wire).
    - On Amazon: [SanDisk Optimus GX C50, 2 TB]({amazon:B0H8YDQQKW}). The listing says it is officially licensed for
      Xbox Series X|S.
- **A headset, if you play late or share the room.** On PS5, GTA 6 supports Tempest 3D Audio (Sony's GTA VI page).
  Pick one made for your console:
  - On Amazon:
    - [PlayStation PULSE wireless headset]({amazon:B0HNMCHPBB}): Sony lists PS5, PC and Mac.
    - [Xbox Wireless Headset]({amazon:B0DH689JGY}): Xbox lists Series X|S, Xbox One, Windows PCs and Bluetooth phones.
  - [Razer US store (home page)]({razer}): search "BlackShark V3 Pro". The PlayStation edition works with PS5 and PC,
    not Xbox (Razer's spec); the Xbox edition is a separate product.
  - **Lower-cost:** a wired headset with a 3.5 mm plug goes into the controller. Both the DualSense and the Xbox Wireless
    Controller have a 3.5 mm jack (Sony, Xbox).
- **A second controller, if two people play or one is always charging.**
  - On Amazon:
    - [DualSense wireless controller (Midnight Black)]({amazon:B0FY6Y9WZT}).
    - [Xbox Wireless Controller + USB-C cable]({amazon:B0F1J1JTKP}). Xbox says it runs on AA batteries, so the
      [Xbox Rechargeable Battery + USB-C cable]({amazon:B08DFB4889}) is the add-on if you'd rather recharge.
  - [Razer US store (home page)]({razer}):
    - Search "Wolverine V3 Pro": Xbox Series X|S and PC only, per Razer.
    - Search "Quick Charging Stand for PS5": holds a DualSense. A stand is optional, since Sony says the DualSense
      charges over USB Type-C while you play.

**Not needed for GTA 6**

- **A PS5 Pro, if you already have a PS5.**
  - GTA 6 targets 30 FPS on every console, PS5 Pro included (Rockstar, as reported).
  - The Pro adds PSSR upscaling and ray-traced shadows, and Sony notes a compatible display is required.
  - Details: [PS5 Pro for GTA 6](/guides/gta-6-ps5-pro-worth-it/).
- **A 120 Hz TV or monitor just for GTA 6:** the console target is 30 FPS.
- **A DualSense Edge or a "GTA 6" controller to get the game's controller effects.** Sony's GTA VI page lists vibration
  and trigger effects for the standard DualSense wireless controller. The DualSense Edge adds remappable buttons,
  adjustable triggers and stick sensitivity, and swappable profiles (Sony): a comfort choice, not a requirement.
- **A USB drive as your GTA 6 fix:** on PS5 and Xbox Series X|S it can store the game but not play it.
- **An Xbox "adapter" that holds a separate M.2 SSD:** it isn't a Storage Expansion Card for Xbox Series X|S, the format
  Xbox supports in that port.
- **A disc drive:** the boxed GTA 6 is a download code, with no disc in the box (Rockstar).

<p class="sources">Sources:
- PlayStation Support: M.2 SSD and USB extended storage pages (read Dec 1, 2026).
- PlayStation: Grand Theft Auto VI page (read Dec 1, 2026).
- PlayStation: DualSense, DualSense Edge and PULSE wireless headset pages (read Nov 30-Dec 1).
- Xbox Wire storage primer (read Nov 30).
- xbox.com: Xbox Wireless Controller and Xbox Wireless Headset pages (read Nov 30-Dec 1).
- Samsung US product page (read Dec 1).
- razer.com product pages (read Dec 1).
- Rockstar Games GTA VI page.
- Frame rate: Rockstar, as reported by TechRadar and TweakTown.</p>

### GTA 6 gear: compatibility FAQ

**1. What do I need to play GTA 6, and how much space?**
- A PS5 (any model, including PS5 Pro) or an Xbox Series X|S.
- Not a PS4: PlayStation says the game "is not playable on PlayStation 4".
- On Xbox One it can only be streamed through Xbox Cloud Gaming with a bought copy (Xbox Wire). There's no PC version
  yet.
- Space: PlayStation says to clear at least 212 GB on a PS5. On Xbox, check the size on the game's Xbox Store page
  before you buy storage.

*Sources: PlayStation, Grand Theft Auto VI page (read Dec 1, 2026); Xbox Wire, GTA VI on Xbox Cloud Gaming (Nov 10,
2026).*

**2. Can I play GTA 6 from an external USB drive?**
- No, on either console family.
- On PS5, USB extended storage can store PS5 games, but you copy them back to console storage to play.
- On Xbox Series X|S, games made for Series X|S play only from the internal SSD or a Storage Expansion Card; a USB 3.1
  drive can store them.
- To play from extra storage you need an M.2 SSD with a heatsink (PS5) or a Storage Expansion Card (Xbox).

*Sources: PlayStation Support, USB extended storage on PS5 consoles (read Dec 1, 2026); Xbox Wire storage primer (read
Nov 30, 2026).*

**3. Which M.2 SSD fits a PS5 or PS5 Pro?**

Sony's rules:
- PCIe Gen4 x4 M.2 NVMe (M key), 250 GB to 8 TB.
- Sizes 2230, 2242, 2260, 2280 or 22110.
- 5,500 MB/s or faster recommended.
- A heatsink or heat-transfer sheet, at most 25 mm wide and 11.25 mm thick in total.
- M.2 SATA drives aren't supported.

The PS5 Pro (CFI-7000 model group) follows the same install steps as the PS5 Slim. Sony says it can't guarantee every
drive that meets the specs will work.

One example that meets them: the [Samsung 990 PRO with Heatsink, 1 TB]({amazon:B0BHJGV9WR}), which Samsung lists as
PS5 compatible. Make sure the listing says "with Heatsink".

*Sources: PlayStation Support, How to add an M.2 SSD to a PS5 console (read Dec 1, 2026); Samsung US 990 PRO with
Heatsink page (read Dec 1, 2026).*

**4. Is there an official GTA 6 controller? Do I need it, or a DualSense Edge?**
- Sony sells a DualSense Grand Theft Auto VI Limited Edition, in Black or White, on
  [playstation.com](https://www.playstation.com/en-us/accessories/) (not an affiliate link).
- You don't need it for GTA 6's controller features: Sony's GTA VI page lists vibration and trigger effects for the
  DualSense wireless controller.
- The DualSense Edge adds remappable buttons, adjustable triggers and stick sensitivity, and swappable profiles. It's
  optional.
- "GTA 6" controllers and skins sold by other companies aren't made by Sony: check the seller.
- On Xbox, the Xbox Wireless Controller works on Series X|S (xbox.com).

*Sources: PlayStation accessories and DualSense Edge pages (read Dec 1, 2026); PlayStation Grand Theft Auto VI page
(read Dec 1, 2026); xbox.com Xbox Wireless Controller (read Dec 1, 2026).*

**5. Which headset works with GTA 6 on PS5 or Xbox?**
- One made for your console.
- PS5: Sony's [PULSE wireless headset]({amazon:B0HNMCHPBB}), listed for PS5, PC and Mac.
- Xbox: Microsoft's [Xbox Wireless Headset]({amazon:B0DH689JGY}), listed for Series X|S, Xbox One, Windows PCs and
  Bluetooth phones.
- Razer's BlackShark V3 Pro comes in separate PlayStation and Xbox editions, and the PlayStation edition doesn't list
  Xbox ([Razer US store (home page)]({razer}), US delivery only).
- Any wired headset with a 3.5 mm plug works through the controller's headset jack.

*Sources: PlayStation PULSE wireless headset page and xbox.com Xbox Wireless Headset page (read Nov 30, 2026); Sony
DualSense and xbox.com controller pages (3.5 mm jack); razer.com BlackShark V3 Pro product pages (read Dec 1, 2026).*

**6. Do I need a PS5 Pro or a 120 Hz TV for GTA 6?**
- No. GTA 6 targets 30 FPS on every console, including the PS5 Pro (Rockstar, as reported). Rockstar told Kotaku on
  Nov 18 that no performance mode is coming before a PC version (as reported by HotHardware).
- Sony lists GTA 6 as PS5 Pro Enhanced, with PSSR and ray-traced shadows, and says a compatible display is required.
- That's a sharper picture, not a higher frame rate.

*Sources: PlayStation, Grand Theft Auto VI page (read Dec 1, 2026); TechRadar and TweakTown (Rockstar's 30 FPS target);
HotHardware (Nov 18).*

### Small fixes on /gear/ (same build)
1. "Make room for GTA 6" box:
   - Change "GTA 6 is up to 212 GB" to "PlayStation says to clear at least 212 GB on a PS5 for GTA 6". Sony's wording
     is a minimum to clear, not a maximum size.
2. "Get it fast" box:
   - Change "...fast, free delivery on launch-week orders" to "New to Prime? Amazon offers a free trial; the terms are on
     Amazon's page." The launch week is over, and the trial length/terms weren't verified today.
3. "Play and record better":
   - Replace the DualSense and headset *searches* with the verified `/dp/` picks above.
   - **Remove the capture-card search.** No model has been verified on a maker page, and the search shows mostly
     unbranded results, so there is no compatibility note.

---

## ESPAÑOL (/es/equipo/, bloque ES_GEAR)

Latin American Spanish throughout: "control" (not "mando"), "audífonos" (not "auriculares"), "PS5", "Xbox Series X|S".

### Qué vale la pena comprar para GTA 6 (y qué no)

<small>Como afiliado de Amazon, gano una comisión por las compras que cumplen los requisitos (As an Amazon Associate I
earn from qualifying purchases). Vice Replay también puede ganar una comisión por compras que cumplan los requisitos
hechas con nuestro enlace de Razer. No sube tu precio. No hemos probado estos productos: los datos vienen de los
fabricantes de las consolas y de los productos. Los enlaces llevan a tiendas de EE. UU.; desde México u otros países
revisa el envío y el precio final.</small>

**Vale la pena, si resuelve un problema que tienes**

- **Almacenamiento, si tu consola está llena.** PlayStation pide liberar al menos 212 GB en una PS5 para GTA 6. Antes
  prueba [lo gratis para hacer espacio](/es/guias/espacio-gta-6/).
  - **PS5 o PS5 Pro:** el almacenamiento extra que juega juegos de PS5 es un SSD M.2 NVMe (PCIe Gen4) interno con
    disipador, de 250 GB a 8 TB (soporte de PlayStation).
    - En Amazon EE. UU.: [Samsung 990 PRO con disipador, 1 TB]({amazon:B0BHJGV9WR}). Samsung lo indica como compatible
      con PS5.
  - **Xbox Series X|S:** la tarjeta de expansión de almacenamiento para Xbox Series X|S es el único almacenamiento extra
    que juega juegos de Series X|S (Xbox Wire).
    - En Amazon EE. UU.: [SanDisk Optimus GX C50, 2 TB]({amazon:B0H8YDQQKW}). El anuncio dice que tiene licencia
      oficial para Xbox Series X|S.
- **Audífonos, si juegas de noche o compartes el cuarto.** En PS5, GTA 6 usa el audio 3D Tempest (página de GTA VI de
  Sony). Elige unos hechos para tu consola:
  - En Amazon EE. UU.:
    - [Audífonos inalámbricos PlayStation PULSE]({amazon:B0HNMCHPBB}): Sony los indica para PS5, PC y Mac.
    - [Audífonos inalámbricos Xbox]({amazon:B0DH689JGY}): Xbox los indica para Series X|S, Xbox One, PC con Windows y
      celulares con Bluetooth.
  - [Tienda Razer de EE. UU. (página principal, solo envíos dentro de EE. UU.)]({razer}): busca "BlackShark V3 Pro". La
    edición para PlayStation funciona con PS5 y PC, no con Xbox (ficha de Razer); la de Xbox es otro producto.
  - **Más barato:** unos audífonos con cable y conector de 3.5 mm van en el control. El DualSense y el control
    inalámbrico de Xbox tienen entrada de 3.5 mm (Sony, Xbox).
- **Un segundo control, si juegan dos personas o siempre hay uno cargando.**
  - En Amazon EE. UU.:
    - [Control inalámbrico DualSense (Midnight Black)]({amazon:B0FY6Y9WZT}).
    - [Control inalámbrico Xbox + cable USB-C]({amazon:B0F1J1JTKP}). Xbox dice que usa pilas AA; si prefieres
      recargar, existe la [batería recargable Xbox + cable USB-C]({amazon:B08DFB4889}).
  - [Tienda Razer de EE. UU. (página principal, solo envíos dentro de EE. UU.)]({razer}):
    - Busca "Wolverine V3 Pro": solo Xbox Series X|S y PC, según Razer.
    - Busca "Quick Charging Stand for PS5": base de carga para el DualSense. Es opcional, porque según Sony el DualSense
      carga por USB tipo C mientras juegas.

**No hace falta para GTA 6**

- **Una PS5 Pro, si ya tienes PS5.**
  - GTA 6 apunta a 30 FPS en todas las consolas, también en la PS5 Pro (Rockstar, según lo publicado).
  - La Pro suma escalado PSSR y sombras con trazado de rayos, y Sony aclara que hace falta una pantalla compatible.
  - Más en [¿Vale la pena la PS5 Pro para GTA 6?](/es/guias/ps5-pro-gta-6-vale-la-pena/).
- **Una tele o monitor de 120 Hz solo para GTA 6:** en consola el objetivo es 30 FPS.
- **Un DualSense Edge o un control "de GTA 6" para tener los efectos del control.** La página de GTA VI de Sony indica
  vibración y efectos de gatillo con el control inalámbrico DualSense normal. El DualSense Edge suma botones
  reasignables, gatillos y sensibilidad de sticks ajustables y perfiles intercambiables (Sony): es por comodidad, no un
  requisito.
- **Un disco USB como solución para GTA 6:** en PS5 y Xbox Series X|S puede guardar el juego, pero no jugarlo.
- **Un "adaptador" para Xbox que lleva un SSD M.2 aparte:** no es una tarjeta de expansión de almacenamiento para Xbox
  Series X|S, que es el formato que admite ese puerto.
- **Un lector de discos:** la edición en caja de GTA 6 trae un código de descarga, sin disco (Rockstar).

<p class="sources">Fuentes:
- Soporte de PlayStation: páginas de SSD M.2 y almacenamiento USB ampliado (revisadas el 1 de dic. de 2026).
- PlayStation: página de Grand Theft Auto VI (revisada el 1 de dic. de 2026).
- PlayStation: páginas del DualSense, DualSense Edge y audífonos PULSE (30 nov.-1 dic.).
- Xbox Wire: guía de almacenamiento (30 nov.).
- xbox.com: control y audífonos inalámbricos Xbox (30 nov.-1 dic.).
- Página de Samsung EE. UU. (1 dic.).
- Fichas de razer.com (1 dic.).
- Página de GTA VI de Rockstar Games.
- FPS: Rockstar, según TechRadar y TweakTown.</p>

### Equipo para GTA 6: preguntas de compatibilidad

**1. ¿Qué necesito para jugar GTA 6 y cuánto espacio ocupa?**
- Una PS5 (cualquier modelo, también la PS5 Pro) o una Xbox Series X|S.
- En PS4 no: PlayStation dice que el juego no se puede jugar en PlayStation 4.
- En Xbox One solo se puede jugar en streaming con Xbox Cloud Gaming y una copia comprada (Xbox Wire). Todavía no hay
  versión de PC.
- Espacio: PlayStation pide liberar al menos 212 GB en una PS5. En Xbox, revisa el tamaño en la página del juego en la
  tienda de Xbox antes de comprar almacenamiento.

*Fuentes: PlayStation, página de Grand Theft Auto VI (revisada el 1 de dic. de 2026); Xbox Wire, GTA VI en Xbox Cloud
Gaming (10 de nov. de 2026).*

**2. ¿Puedo jugar GTA 6 desde un disco USB externo?**
- No, en ninguna de las dos consolas.
- En PS5, el almacenamiento USB ampliado puede guardar juegos de PS5, pero para jugarlos hay que copiarlos de vuelta a
  la consola.
- En Xbox Series X|S, los juegos hechos para Series X|S solo se juegan desde el SSD interno o una tarjeta de expansión;
  un disco USB 3.1 solo los guarda.
- Para jugar desde almacenamiento extra necesitas un SSD M.2 con disipador (PS5) o una tarjeta de expansión (Xbox).

*Fuentes: Soporte de PlayStation, almacenamiento USB ampliado en PS5 (revisado el 1 de dic. de 2026); Xbox Wire, guía de
almacenamiento (revisada el 30 de nov. de 2026).*

**3. ¿Qué SSD M.2 le sirve a una PS5 o PS5 Pro?**

Las reglas de Sony:
- M.2 NVMe PCIe Gen4 x4 (llave M), de 250 GB a 8 TB.
- Tamaños 2230, 2242, 2260, 2280 o 22110.
- Se recomiendan 5,500 MB/s o más.
- Con disipador o lámina térmica, de máximo 25 mm de ancho y 11.25 mm de grosor en total.
- Los M.2 SATA no sirven.

La PS5 Pro (grupo de modelos CFI-7000) se instala con los mismos pasos que la PS5 Slim. Sony aclara que no puede
garantizar que funcione todo SSD que cumpla las especificaciones.

Un ejemplo que las cumple: el [Samsung 990 PRO con disipador, 1 TB]({amazon:B0BHJGV9WR}), que Samsung indica como
compatible con PS5. Revisa que el anuncio diga "with Heatsink" (con disipador).

*Fuentes: Soporte de PlayStation, cómo agregar un SSD M.2 a la PS5 (revisado el 1 de dic. de 2026); página del Samsung
990 PRO con disipador en Samsung EE. UU. (revisada el 1 de dic. de 2026).*

**4. ¿Hay un control oficial de GTA 6? ¿Lo necesito, o un DualSense Edge?**
- Sony vende el DualSense Grand Theft Auto VI Limited Edition, en negro o blanco, en
  [playstation.com](https://www.playstation.com/es-mx/accessories/) (no es enlace de afiliado).
- No hace falta para los efectos del control en GTA 6: la página de GTA VI de Sony indica vibración y efectos de gatillo
  con el control inalámbrico DualSense.
- El DualSense Edge suma botones reasignables, gatillos y sensibilidad de sticks ajustables y perfiles intercambiables.
  Es opcional.
- Los controles y skins "de GTA 6" que venden otras empresas no son de Sony: revisa quién vende.
- En Xbox, el control inalámbrico Xbox funciona en Series X|S (xbox.com).

*Fuentes: PlayStation, páginas de accesorios y del DualSense Edge (revisadas el 1 de dic. de 2026); PlayStation, página
de Grand Theft Auto VI (1 de dic. de 2026); xbox.com, control inalámbrico Xbox (1 de dic. de 2026).*

**5. ¿Qué audífonos sirven para GTA 6 en PS5 o Xbox?**
- Unos hechos para tu consola.
- PS5: los [audífonos inalámbricos PULSE]({amazon:B0HNMCHPBB}) de Sony, indicados para PS5, PC y Mac.
- Xbox: los [audífonos inalámbricos Xbox]({amazon:B0DH689JGY}) de Microsoft, indicados para Series X|S, Xbox One, PC
  con Windows y celulares con Bluetooth.
- Los Razer BlackShark V3 Pro tienen ediciones separadas para PlayStation y Xbox, y la de PlayStation no indica Xbox
  ([tienda Razer de EE. UU. (página principal)]({razer}), solo envíos dentro de EE. UU.).
- Cualquier audífono con cable y conector de 3.5 mm funciona en la entrada del control.

*Fuentes: PlayStation, audífonos inalámbricos PULSE, y xbox.com, audífonos inalámbricos Xbox (revisadas el 30 de nov. de
2026); páginas del DualSense y del control Xbox (entrada de 3.5 mm); fichas de BlackShark V3 Pro en razer.com
(revisadas el 1 de dic. de 2026).*

**6. ¿Necesito una PS5 Pro o una tele de 120 Hz para GTA 6?**
- No. GTA 6 apunta a 30 FPS en todas las consolas, también en la PS5 Pro (Rockstar, según lo publicado). El 18 de
  noviembre Rockstar le dijo a Kotaku que no habrá modo rendimiento antes de la versión de PC (según HotHardware).
- Sony indica GTA 6 como PS5 Pro Enhanced, con PSSR y sombras con trazado de rayos, y aclara que hace falta una pantalla
  compatible.
- Es una imagen más nítida, no más FPS.

*Fuentes: PlayStation, página de Grand Theft Auto VI (revisada el 1 de dic. de 2026); TechRadar y TweakTown (objetivo de
30 FPS de Rockstar); HotHardware (18 de nov.).*

### Arreglos pequeños en /es/equipo/ (mismo build)
1. Lede:
   - Change "Los botones buscan en Amazon.com con precios actuales" to "Los botones llevan a productos en Amazon.com
     (EE. UU.); el precio y el envío los ves en Amazon". The buttons are now `/dp/` product links, not searches.
2. ES_GEAR:
   - "Control inalámbrico de Xbox" still points to a search. Use the verified `{amazon:B0F1J1JTKP}` (as on /gear/).
   - Remove "Capturadora para grabar tu gameplay" (search, no verified model).
3. site/gear-advisor.json `es` names use Spain's terms:
   - "Mando inalámbrico DualSense" → "Control inalámbrico DualSense".
   - "Auriculares gaming" → "Audífonos gamer", with "mando" → "control" and "auriculares" → "audífonos" in the
     why/pros/cons lines.
   - Autocomplete shows LatAm phrasing ("gta 6 control ps5 mexico / liverpool / coppel").
4. Spanish site number format: 5,500 MB/s and 11.25 mm match Mexico's decimal point. The advisor currently uses
   "5.500" / "11,25" (Spain style); pick one style site-wide (Mexico: "5,500 MB/s", "11.25 mm").

---

## Checks before this goes live (main chat)
- [ ] `python -m studio.affiliate status`:
  - Amazon ON on vicereplay.com.
  - Razer gate PASS. If it fails, the `{razer}` lines drop out automatically and the "Razer" disclosure sentence must
    drop with them.
- [ ] Re-check every ASIN untagged on the day of the build, by product page and not by search. Drop any without an
  Amazon.com featured offer. Record the result in content/learn/affiliate-link-status.json.
- [ ] Re-read playstation.com/accessories for the GTA VI Limited Edition DualSense (it may sell out). If it's gone,
  change Q4's first sentence to "Sony released a ... Limited Edition".
- [ ] Spanish Q4 link: confirm https://www.playstation.com/es-mx/accessories/ loads and lists the Limited Edition for
  Mexico. If not, link the en-us page labelled "(tienda de EE. UU.)". Not checked today.
- [ ] Spanish copy says "según lo publicado" for every secondary-sourced claim. Add both FAQs to the page's FAQ
  structured data only if the builder already does that for /gear/.
- [ ] `python -m studio.sitecheck` (disclosure before the first link, `rel="sponsored"`, no disabled merchants) and
  `python -m studio.site_stale`.
