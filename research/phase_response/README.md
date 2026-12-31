# Separator, two-tick response and phase winding

**31.12.2026 · [Последний научный аудит](https://valentin-kretov.github.io/Kretov-Matrix-3.0/audit-ru.html) · [Latest research audit](https://valentin-kretov.github.io/Kretov-Matrix-3.0/audit-en.html)**

Post-freeze studies of Valentin Alexandrovich Kretov’s [Kretov Matrix 3.0](../../CORE_3_0.md). The reference revision is [2ff08a1](https://github.com/Valentin-Kretov/Kretov-Matrix-3.0/tree/2ff08a12cade6410051622eb9a6252e4c527f21e). The studies below use the original graph and specify their own update rules. The hardware implements only the pinned-center baseline.

## What the tests establish

| Study | Rule and observation | Reproducible result |
|---|---|---|
| [Balanced separator and scaling controls](audit/CORE_4_0_PREPRINT.md) | Equal positive and negative populations, no direct opposite-sign edge on the 50-link graph | Seven zeros are necessary and sufficient. With a pinned center, only one minimum pattern up to global reversal satisfies F(s) = −s. The 1/9 slab in a separate cubic control still has 81 opposite contacts. |
| [Two-tick response](phase_lab/Kretov_7_27.md) | Negative sign of neighbor sum at **all** sites, including the center | Of 3,600 balanced six-site launches, 960 give −7/27, 1,680 give zero and 960 give +7/27 for the difference of mean trits at ticks 4 and 5. Pinning the center removes this late difference in every launch. |
| [Phase winding](vortex/Kretov_phase.md) | Published periodic A/B lift. Shared X ports take the positive sign, all other sites the negative sign | Four simultaneous writes on a prepared background generate four-tick center sequences with opposite winding numbers. The empty-shell and all-negative controls settle to period two at the tested sizes. |
| [SystemVerilog cell](rtl/kretov_npu_cell.sv) | Pinned C, negative sign at each shell site, synchronous register | The [testbench](rtl/rtl_test.py) checks wiring against Cell.nodes and 10,436 clock edges against the Python reference. Generic synthesis checks 54 flip-flops. FPGA timing and placement remain untested. |

**Scope.** The count of neutral sites, a difference of two means and an instantaneous mean can all yield 7/27. None by itself defines a rotation in turns. The phase experiment measures a one-tick offset in a four-tick sequence. Its rational first-harmonic readings cannot have an exact phase difference of 7/27 turns. The research notes give the derivations in Russian. This directory does not change the frozen benchmarks or declare a release.

## Reproduce from repository root

Use Python 3.10+ with assertions enabled. NumPy is needed for the phase and vortex suites. For RTL use a C++ toolchain, make, Verilator (tested with 5.054) and Yosys (tested with 0.72). The synthesis check names a version-specific internal flip-flop type. Set YOSYS=yowasp-yosys if using YoWASP.

```bash
python -B verify_all.py
python -B research/phase_response/verify.py audit
python -B research/phase_response/verify.py phase_lab
python -B research/phase_response/verify.py vortex
python -B research/phase_response/verify.py rtl
```

With all dependencies installed, run all four new suites and save both CSV tables in a new directory outside the checkout.

```bash
python -B research/phase_response/verify.py all --tables ../kretov-tables
```

The runner uses temporary working directories. A nonzero exit indicates a failed assertion, build or dependency. The baseline uses only the Python standard library. The research suites are separate from verify_all.py.

## Как читать результаты

- В walls.csv записаны полные численности по тактам до первого повтора состояния включительно. Поле unequal считает связи с разными тритами, opposite — только прямые контакты плюса с минусом. Режим wall запрещает мгновенный переворот. Режим hold дополнительно сохраняет трит при равенстве вкладов. Это контрольные правила. Произведение двух графов на 729 узлах также является отдельной гипотезой.
- В starts.csv перечислены 3600 подготовок. Столбцы Q0…Q5 содержат суммы тритов. Разность Q4−Q5 делится на 27 только при интерпретации. Прямой запуск с закреплённым центром проверяется в phase_lab/controls.py.
- В vortex/check.py размер L считает ячейки по каждой оси. Общие порты учитываются один раз в сети и в каждом локальном показании своих соседей. Проверка ошибок в vortex/faults.py требует возврата всей сети в ту же фазу.
- В RTL младшая пара битов хранит C. Порядок задаёт geometry.cell.Cell.nodes. Сброс синхронный. Недопустимая загрузка удерживает состояние и поднимает bad_load.
