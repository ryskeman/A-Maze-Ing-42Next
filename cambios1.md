# Cambios a-maze-ing

## Build

1. No se que se está generando con `make build`, pero solo tiene que entrar la parte de la generación
2. La generación se debe hacer en una única clase llamada MazeGenerator, dentro de un modulo sin dependencias
3. Tiene que tener su propia documentación: (instalación, instanciación y uso, parámetros custom (seed, algorithm), como acceder a estructura y solución)
4. En el README principal (no la documentación esta) debe tener una pequeña versión de esa documentación
5. El fichero mazegen-1.0.0...any.whl debe estar en la raiz del proyecto y subir a git
6. No hay que generar el tar.gz

La prueba de esto es que si borras (o renombras) la carpeta "maze", y luego instalas con pip mazegen....whl, el programa debe seguir funcionando.

## Algoritmo Generación

1. El seed no está funcionando en generaciones consecutivas, solo en la primera
2. Al algoritmo le da igual que hayas puesto PERFECT=True o PERFECT=False, siempre lo genera perfecto
3. Como siempre lo hace perfecto, no sabemos si hace comprobacion de 3x3 open area
4. Como siempre lo hace perfecto, no sabemos si hace comprobacion de al menos dos loops
5. Como siempre lo hace perfecto, no sabemos si hace comprobacion de corners + center reachable

## General

1. Pasarle a la IA que regenere comentarios para encajar con el PEP 257 estilo google (algunos son solo una explicacion)
2. Ver si borrar tests (subject: "Create test programs to verify project functionality (not submitted or graded)")

## Bonus

1. El laberinto debe tener (0+2) dead-ends o (0+0) si es pequeño (te lo dice el maze_analyzer.py) en modo PERFECT=False
2. Debe haber varios algoritmos de generación (crear algoritmo y una variable en config)
3. No hay ninguna animación de generación (esto debería ir paso a paso y repintando el laberinto una y otra vez)
