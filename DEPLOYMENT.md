# 🚀 GUÍA DE DEPLOYMENT - Mapa MTB Arauco

## ✅ PASO 1: Descargar el proyecto

Ya tienes todos los archivos listos en la carpeta `arauco-mtb`.

**Archivos incluidos:**
- ✅ index.html (mapa principal)
- ✅ js/app.js (lógica del mapa)
- ✅ rutas.geojson (15 rutas procesadas)
- ✅ metadata.json (información de rutas)
- ✅ kmz/ (16 archivos KMZ originales)
- ✅ scripts/process_kmz.py (para agregar rutas futuras)
- ✅ README.md (documentación completa)

---

## ✅ PASO 2: Crear repositorio en GitHub

### Opción A: GitHub.com (más fácil)

1. **Ve a:** https://github.com/new

2. **Completa:**
   - Repository name: `arauco-mtb`
   - Description: "Mapa interactivo MTB Arauco"
   - Public ✅
   - NO marcar "Add README"

3. **Click:** "Create repository"

---

## ✅ PASO 3: Subir archivos

### Método 1: Subir directamente en GitHub (MÁS FÁCIL)

1. En la página del repo recién creado, click **"uploading an existing file"**

2. **Arrastra toda la carpeta `arauco-mtb`** a la ventana del navegador
   (O click "choose your files" y selecciona todo)

3. Espera a que suban todos los archivos (puede tomar 2-3 minutos)

4. En "Commit message" escribe: `Mapa MTB Arauco v1.0`

5. Click **"Commit changes"**

---

### Método 2: GitHub Desktop (si prefieres app)

1. Descarga GitHub Desktop: https://desktop.github.com/

2. Instala y conecta tu cuenta GitHub

3. File > New Repository:
   - Name: `arauco-mtb`
   - Local Path: (selecciona donde guardaste la carpeta)

4. **Copia todos los archivos** a esa carpeta

5. En GitHub Desktop verás los cambios

6. Click **"Commit to main"**

7. Click **"Publish repository"**

---

### Método 3: Terminal (si sabes usar Git)

```bash
cd arauco-mtb
git init
git add .
git commit -m "Mapa MTB Arauco v1.0"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/arauco-mtb.git
git push -u origin main
```

---

## ✅ PASO 4: Activar GitHub Pages

1. **Ve a tu repositorio** en GitHub

2. Click **"Settings"** (arriba a la derecha)

3. En el menú izquierdo, click **"Pages"**

4. En "Source":
   - Branch: **main**
   - Folder: **/ (root)**

5. Click **"Save"**

6. **¡Listo!** En 1-2 minutos verás un mensaje:
   ```
   Your site is live at https://TU-USUARIO.github.io/arauco-mtb/
   ```

---

## 🎉 ¡TU MAPA YA ESTÁ EN LÍNEA!

Abre la URL en tu navegador:
```
https://TU-USUARIO.github.io/arauco-mtb/
```

Deberías ver:
- ✅ Mapa centrado en Arauco
- ✅ Panel lateral con 15 rutas
- ✅ Colores por dificultad
- ✅ Click en rutas para detalles
- ✅ Botones de descarga KMZ

---

## 📱 Probar en mobile

1. Abre el link en tu teléfono
2. El panel debe aparecer abajo
3. Puedes deslizarlo hacia arriba/abajo
4. Todas las funciones deben trabajar

---

## 🔧 Si algo no funciona

### El mapa no carga:
1. Verifica que todos los archivos se subieron
2. Espera 2-3 minutos después de activar Pages
3. Prueba en modo incógnito del navegador

### Las rutas no aparecen:
1. Haz zoom al mapa (las rutas se ven desde zoom 10)
2. Verifica que `rutas.geojson` se subió correctamente
3. Abre DevTools (F12) y revisa errores en Console

### Los KMZ no descargan:
1. Verifica que la carpeta `kmz/` tiene los 16 archivos
2. Revisa que GitHub Pages esté activo

---

## 📧 ¿Necesitas ayuda?

Envíame:
1. La URL de tu repositorio
2. Screenshot del error
3. Lo que estabas intentando hacer

---

## 🎯 Próximos pasos (opcional)

- [ ] Agregar tu logo en el panel
- [ ] Personalizar colores
- [ ] Agregar más rutas
- [ ] Compartir con la comunidad MTB

---

**🚵 ¡Felicitaciones por tu mapa profesional!**
