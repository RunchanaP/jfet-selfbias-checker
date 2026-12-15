# Validation (Step 7)

> บันทึกผลตรวจจากการรันจริงบนเครื่อง (CLI) + เปรียบเทียบค่าที่คาดจากสมการ
> คำสั่งที่ใช้: `set PYTHONIOENCODING=utf-8` แล้ว `py src/main.py ...` (PowerShell: `$env:PYTHONIOENCODING='utf-8'`)

## Test Cases (อย่างน้อย 4 เคส: J1, J3, J4, J5)

| Case | Input / เงื่อนไข | Expected (จากสมการ/กติกา) | Observed (จากโปรแกรม) | PASS/FAIL |
|---|---|---|---|---|
| J1 | IDSS=8 mA, VP=-4 V, VGS=0 V | ID = IDSS = 8 mA | `VGS=0 V -> ID=8 mA (Valid)` | PASS |
| J3 | IDSS=8 mA, VP=-4 V, VGS=-2 V | ID = 8*(1 - (-2)/(-4))^2 = 8*(1-0.5)^2 = 8*0.25 = 2 mA | `VGS=-2 V -> ID=2 mA (Valid)` | PASS |
| J4 | VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V | ต้องได้ราก physical (VP<=VGSQ<=0), ตรวจ VGS=-ID*RS, VDS และ saturation | `IDQ=2 mA, VGSQ=-2 V, VDS=9 V, Status: Valid` (`VDS >= VGS-VP` ผ่าน) | PASS |
| J5 | เหมือน J4 แต่ VDD=6 V | โมเดล saturation ต้องถูกตรวจ; ค่าคำนวณอาจได้แต่ถ้า VDS < VGS-VP ต้อง Warning | `IDQ=2 mA, VGSQ=-2 V, VDS=0 V, Status: Warning (model not applicable)` พร้อมเหตุผล `VDS (0 V) < VGS-VP (2 V)` | PASS |
| J2 (extra) | IDSS=8 mA, VP=-4 V, VGS=VP=-4 V | Cutoff boundary: ID = 0 mA | `VGS=-4 V -> ID=0 mA (Cutoff)` | PASS |
| J6 (extra) | VP=+4 V (ผิดเงื่อนไข N-channel) | Invalid Input ไม่คำนวณต่อ | `Invalid Input: VP must be < 0 V for an N-channel JFET (VP = VGS(off)).` | PASS |

## Manual Reference Calculation (แสดงการแทนค่า)

### Transfer (J3)
สูตร: `ID = IDSS * (1 - VGS/VP)^2` (ใช้ได้เมื่อ `VP <= VGS <= 0`, VP<0)  
แทนค่า: `IDSS=8 mA, VP=-4 V, VGS=-2 V`  
`ID = 8 * (1 - (-2)/(-4))^2 = 8 * (1 - 0.5)^2 = 8 * (0.5)^2 = 8 * 0.25 = 2 mA`  
ตรงกับโปรแกรม: `2 mA` (PASS)

### Self-Bias (J4)
สูตร: `VGS = -ID*RS`, `VDS = VDD - ID*(RD+RS)`, และต้องสอดคล้องกับ Shockley  
แทนค่า: `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` (หน่วย mA*kΩ = V)  
สมมติรากที่ได้ `IDQ=2 mA`:
- `VGSQ = -IDQ*RS = -(2 mA)*(1 kΩ) = -2 V` (อยู่ในช่วง -4 <= -2 <= 0)
- ตรวจ Shockley: `ID = 8*(1 - (-2)/(-4))^2 = 2 mA` (สอดคล้อง)
- `VDS = 15 - (2 mA)*(2+1 kΩ) = 15 - 6 = 9 V`
- ตรวจ Saturation: `VGS - VP = -2 - (-4) = 2 V`, ต้องมี `VDS >= 2 V` => `9 >= 2` ผ่าน  
ตรงกับโปรแกรม: `IDQ=2 mA, VGSQ=-2 V, VDS=9 V, Valid` (PASS)

### Self-Bias Warning (J5)
เปลี่ยนเฉพาะ `VDD=6 V` (ค่าอื่นเท่า J4): `IDQ,VGSQ` จากความสัมพันธ์เดิมยังได้ `2 mA, -2 V` แต่  
`VDS = 6 - (2 mA)*(3 kΩ) = 0 V`  
เงื่อนไข Saturation: `VDS >= VGS-VP` => `0 >= 2` **ไม่ผ่าน**  
ดังนั้นโปรแกรมต้องเตือนว่าโมเดลไม่ครอบคลุม (ไม่ใช่ Q-point ที่เชื่อถือได้) — โปรแกรมแสดง Warning พร้อมค่า (PASS)

## สรุป
- Transfer model (J1/J2/J3) ผ่าน
- Self-bias physical root + region check (J4) ผ่าน
- Warning case (J5) ผ่าน (เตือนถูกต้องและไม่รายงานเป็น Valid)
- Invalid input (J6) ผ่าน
- หมายเหตุ: บนเครื่องนี้ matplotlib ยังติดตั้งไม่เสร็จในรอบแรก แต่โค้ดมี fallback สร้างกราฟเป็น `outputs/transfer_curve.svg` ได้ (มีแกน/หน่วย/ชื่อกราฟ) และผลคำนวณ/ตารางทำงานได้ปกติ
