# jfet-selfbias-checker - Design (Draft)

> Status: APPROVED (อนุมัติให้เริ่มเขียนโค้ดได้) — ผู้ใช้ตรวจแล้วชอบแบบนี้; มีแผนกลับมาเก็บรายละเอียดถ้อยคำภายหลัง
> Design reviewed and approved by me: ชอบโครงสร้างนี้ ครอบคลุม transfer + self-bias + validation และทำทันเวลา (จะกลับมาแก้ถ้อยคำภายหลัง)

## 1) Problem Statement
โปรแกรม CLI นี้ช่วยนักศึกษาวิศวกรรมไฟฟ้าปี 2 ตรวจผลการคำนวณ N-channel JFET ในหัวข้อ Transfer Characteristic และ Self-Bias DC โดยรับพารามิเตอร์วงจรพร้อมหน่วยที่ชัดเจน แล้วแสดงตาราง/กราฟและค่าจุดทำงานพร้อมสถานะความถูกต้องของแบบจำลอง เพื่อให้ผู้ใช้เทียบกับการคำนวณมือและเข้าใจว่าผลลัพธ์เชื่อถือได้หรือไม่

## 2) Scope
- รูปแบบ: Python CLI (รันใน Terminal) + บันทึกกราฟเป็น PNG
- หัวข้อ: N-channel JFET, DC Transfer Characteristic, DC Self-bias (Shockley model)
- หน่วยระบบเดียว: **mA, kΩ, V** (mA × kΩ = V)

### Out of Scope
- MOSFET, BJT
- AC/small-signal analysis, SPICE/ngspice
- Web app / GUI
- ระบบรับคำตอบผู้ใช้เพื่อให้คะแนนถูก/ผิดอัตโนมัติ
- การรองรับหลายระบบหน่วยอัตโนมัติ

## 3) Functional Requirements (FR)
- **FR-01 (Transfer Input/Validation):** โปรแกรมรับ `IDSS (mA)` และ `VP (V)` และตรวจความถูกต้อง (`IDSS > 0`, `VP < 0`) หากไม่ถูกต้องให้แสดง `Invalid Input` พร้อมเหตุผล และไม่คำนวณต่อ
- **FR-02 (Transfer Curve/Table):** โปรแกรมกวาดค่า `VGS` อัตโนมัติจาก `VP` ถึง `0 V` (จำนวนจุดคงที่ เช่น 41 จุด) คำนวณ `ID` ด้วยสมการ Shockley `ID = IDSS*(1 - VGS/VP)^2` ในช่วง `VP <= VGS <= 0` และแสดงตาราง `VGS (V), ID (mA)` พร้อมบันทึกกราฟ `ID (mA) vs VGS (V)` ที่ `outputs/transfer_curve.png`
- **FR-03 (Self-Bias Input/Validation):** โปรแกรมรับ `VDD (V)`, `RD (kΩ)`, `RS (kΩ)`, `IDSS (mA)`, `VP (V)` และตรวจค่า (`VDD>0, RD>0, RS>0, IDSS>0, VP<0`) หากไม่ถูกต้องให้แสดง `Invalid Input`
- **FR-04 (Self-Bias Q-Point):** โปรแกรมคำนวณจุดทำงาน self-bias โดยใช้ `VG≈0`, `VGS = -ID*RS` ร่วมกับสมการ Shockley และเลือกเฉพาะรากที่ `VP <= VGS <= 0` จากนั้นคำนวณ `VDS = VDD - ID*(RD+RS)` และแสดง `IDQ, VGSQ, VDSQ` พร้อมหน่วย
- **FR-05 (Model Validity/Status):** โปรแกรมแสดงสถานะ `Valid`, `Cutoff`, `Invalid Input`, หรือ `Warning (model not applicable)` โดยตรวจเงื่อนไข `VDS >= VGS - VP` สำหรับ saturation; ถ้าไม่ผ่านต้องแสดงค่า `IDQ,VGSQ,VDSQ` ที่คำนวณได้พร้อมข้อความเตือนชัดเจนว่าไม่น่าเชื่อถือ

## 4) Non-Functional Requirements (NFR)
- **NFR-01 (Usability/Clarity):** ผลลัพธ์ทุกค่าต้องระบุหน่วยชัดเจน (mA, V, kΩ) และข้อความสถานะอ่านเข้าใจได้
- **NFR-02 (Correctness/Transparency):** โปรแกรมต้องไม่แสดงผลเป็น `Valid` เมื่อ input ผิดหรือโมเดลไม่ครอบคลุม; ต้องแสดงเหตุผล/สถานะเตือน
- **NFR-03 (Reproducibility):** ผู้ใช้สามารถรันซ้ำด้วยคำสั่งที่ระบุใน README และได้ผลรูปแบบเดียวกันสำหรับ input เดิม

## 5) Input / Output Contract

### Input Contract
| Field | หน่วย | ช่วง/เงื่อนไข | ใช้ใน |
|---|---|---|---|
| `IDSS` | mA | > 0 | Transfer, Self-bias |
| `VP` | V | < 0 (N-channel) | Transfer, Self-bias |
| `VDD` | V | > 0 | Self-bias |
| `RD` | kΩ | > 0 | Self-bias |
| `RS` | kΩ | > 0 | Self-bias |
| `VGS` (sweep) | V | โปรแกรมสร้างอัตโนมัติช่วง `VP..0` | Transfer |

### Output Contract
| Output | รูปแบบ | หน่วย/หมายเหตุ |
|---|---|---|
| Transfer table | ตาราง `VGS, ID` | V, mA |
| Transfer plot | ไฟล์ PNG | `outputs/transfer_curve.png`, แกนมีชื่อ+หน่วย |
| Q-point | `IDQ, VGSQ, VDSQ` | mA, V, V |
| Status | `Valid / Cutoff / Invalid Input / Warning (model not applicable)` | พร้อมข้อความเหตุผล |
| Warning case | แสดงค่า + เตือน | ต้องระบุชัดว่า "ไม่น่าเชื่อถือ/โมเดลไม่ครอบคลุม" |

### Error/Model Rules
- `VP >= 0` หรือ `IDSS <= 0` หรือค่าจำเป็น <= 0 -> `Invalid Input`
- `VGS <= VP` -> `Cutoff` (`ID ≈ 0`)
- `VGS > 0` -> นอกขอบเขตโมเดลนี้ (ไม่ใช้สมการ Shockley ต่อโดยไม่แจ้ง)
- Self-bias root เลือกเฉพาะ `VP <= VGS <= 0`
- Saturation check (N-channel): `VDS >= VGS - VP` ไม่ผ่าน -> `Warning (model not applicable)`

## 6) Acceptance Criteria
- **AC-01 (J1):** `IDSS=8 mA, VP=-4 V, VGS=0 V` -> ได้ `ID = 8 mA`
- **AC-02 (J2):** `IDSS=8 mA, VP=-4 V, VGS=-4 V` -> ได้ `ID = 0 mA` (Cutoff boundary)
- **AC-03 (J3):** `IDSS=8 mA, VP=-4 V, VGS=-2 V` -> โปรแกรมคำนวณ `ID = 2 mA` (เทียบสมการมือได้)
- **AC-04 (J4):** `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=-4 V` -> ได้ Q-point ที่ physical (`VP <= VGSQ <= 0`) พร้อม `IDQ,VGSQ,VDSQ` และตรวจ region; ถ้าผ่านเงื่อนไขแสดง `Valid`
- **AC-05 (J5):** เปลี่ยนจาก J4 เป็น `VDD=6 V` ค่าอื่นเท่าเดิม -> โปรแกรมต้องตรวจเงื่อนไขโมเดลและแสดง `Warning (model not applicable)` หาก `VDS < VGS - VP` (พร้อมค่าและคำเตือน)
- **AC-06 (J6):** `VP >= 0` หรือ input นอกช่วง -> แสดง `Invalid Input` พร้อมข้อความชัดเจน ไม่คำนวณผลปกติ

## 7) Architecture / Data Flow (สำหรับ Step 4 - ร่าง)

```mermaid
flowchart LR
    A[CLI Input<br/>IDSS, VP, VDD, RD, RS<br/>หน่วย: mA, V, kΩ] --> B[Validate Inputs/Units]
    B -->|Invalid| X[Invalid Input<br/>แสดงเหตุผล ไม่คำนวณต่อ]
    B -->|OK| C[Transfer Model<br/>Sweep VGS: VP..0<br/>ID = IDSS*(1-VGS/VP)^2]
    B -->|OK| D[Self-Bias Solver<br/>VGS = -ID*RS<br/>เลือก physical root<br/>คำนวณ VDS]
    C --> E[Result Output]
    D --> F{Model Check<br/>VP<=VGS<=0 ?<br/>VDS >= VGS-VP ?}
    F -->|ผ่าน| G[Status: Valid<br/>แสดง IDQ,VGSQ,VDSQ]
    F -->|ไม่ผ่าน| H[Status: Warning<br/>แสดงค่า + เตือนไม่น่าเชื่อถือ]
    C --> I[Table + Plot<br/>outputs/transfer_curve.png]
    G --> E
    H --> E
    I --> E
```

โมดูลที่วางแผน:
- `src/jfet_model.py`: คำนวณ `id_from_vgs`, sweep `VGS` จาก `VP..0`, สร้างตาราง/ข้อมูลกราฟ
- `src/self_bias.py`: แก้ Q-point (self-bias), ตรวจช่วง physical root และ saturation, คืนค่า+สถานะ
- `src/main.py`: CLI entrypoint, รับ input, เรียกโมดูล, พิมพ์ผล และบันทึกกราฟ

## 8) Approval
- [x] Design reviewed and approved by me
- เหตุผลที่อนุมัติ: ชอบโครงสร้างนี้ ครอบคลุมโจทย์ Lab 5 และทำทันเวลา (จะกลับมาแก้ถ้อยคำ/รายละเอียดภายหลัง)
- วันที่/เวลาอนุมัติ: 2026-12-15 (ก่อนเริ่ม implement)
