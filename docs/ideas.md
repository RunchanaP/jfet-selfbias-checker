# jfet-selfbias-checker - Ideas

## Before AI
- ผู้ใช้: นักศึกษาวิศวกรรมไฟฟ้า ชั้นปีที่ 2 ที่เรียนเรื่อง N-channel JFET
- ปัญหา: ตอนคำนวณ Transfer Characteristic และจุดทำงาน Self-Bias ด้วยมือมักใช้เวลานานและเสี่ยงผิดพลาด เช่น ผสมหน่วย ลืมเช็กช่วงที่สมการ Shockley ใช้ได้ หรือเลือกรากที่ไม่สมเหตุผลทางฟิสิกส์ จึงต้องการเครื่องมือช่วยตรวจคำตอบและช่วยให้เข้าใจความสัมพันธ์ของพารามิเตอร์กับผลลัพธ์
- Input:
  - Transfer: IDSS (mA, > 0), VP (V, < 0 สำหรับ N-channel) โดยโปรแกรมกวาด VGS อัตโนมัติจาก VP ถึง 0 V
  - Self-bias: VDD (V, > 0), RD (kΩ, > 0), RS (kΩ, > 0), IDSS (mA, > 0), VP (V, < 0)
  - หน่วยที่ใช้สอดคล้องกันทั้งระบบ: mA, kΩ, V (ไม่ผสมหน่วยโดยไม่แปลง)
- Output (CLI):
  - ตารางค่าและกราฟ ID (mA) vs VGS (V) ช่วง VP ถึง 0 V (บันทึกกราฟเป็นไฟล์ภาพ เช่น outputs/transfer_curve.png)
  - ค่า Q-point: IDQ, VGSQ, VDSQ พร้อมหน่วย
  - สถานะ: Valid / Cutoff / Invalid Input / Warning (model not applicable)
  - หากเป็น Warning: ยังแสดงค่า IDQ, VGSQ, VDSQ ที่คำนวณได้ แต่ต้องมีข้อความเตือนชัดเจนว่าไม่น่าเชื่อถือ/โมเดลไม่ครอบคลุม
- ข้อควรระวังทาง Engineering Electronics:
  - N-channel JFET ใช้ VP = VGS(off) < 0
  - สมการ Shockley: ID = IDSS*(1 - VGS/VP)^2 ใช้ได้เมื่อ VP <= VGS <= 0
  - VGS <= VP ถือเป็น Cutoff (ID ประมาณ 0); VGS > 0 อยู่นอกขอบเขตแลบนี้
  - Self-bias: VG≈0, VGS = -ID*RS และต้องเลือกเฉพาะรากที่อยู่ในช่วง VP <= VGS <= 0
  - ตรวจ Saturation: VDS = VDD - ID*(RD+RS) ต้อง >= VGS - VP ถ้าไม่ผ่านให้เตือนชัดว่าไม่น่าเชื่อถือ (ไม่รายงานเป็น Valid)
  - ห้ามผสมหน่วยโดยไม่แปลง (mA*kΩ = V)

## My Scope (draft)
- ชื่อโปรเจกต์: jfet-selfbias-checker
- รูปแบบโปรแกรม: Python CLI (รันด้วยคำสั่งใน Terminal) + บันทึกกราฟเป็นไฟล์ PNG
- Problem statement: โปรแกรมนี้ช่วยนักศึกษาวิศวกรรมไฟฟ้าปี 2 ตรวจผลการคำนวณ N-channel JFET ทั้ง Transfer Characteristic และ Self-Bias DC โดยรับพารามิเตอร์พร้อมหน่วยที่ชัดเจน แล้วแสดงกราฟ/ตารางและค่าจุดทำงานพร้อมสถานะความถูกต้องของแบบจำลอง เพื่อให้ผู้ใช้เทียบกับการคำนวณมือและเข้าใจผลลัพธ์ได้ง่ายขึ้น
- Minimum features (ทำวันนี้):
  1. รับ IDSS, VP แล้วสร้างตาราง+กราฟ ID-VGS (กวาด VGS จาก VP ถึง 0 V)
  2. รับ VDD, RD, RS, IDSS, VP แล้วคำนวณ IDQ, VGSQ, VDSQ
  3. ตรวจ input/ช่วงโมเดล และแสดงสถานะ Valid/Cutoff/Invalid Input/Warning
- Out-of-scope: MOSFET, AC analysis, SPICE/ngspice, Web/GUI, ระบบรับคำตอบผู้ใช้เพื่อให้คะแนนถูก/ผิดอัตโนมัติ
- เหตุผลที่เลือกขอบเขตนี้: ครอบคลุมโจทย์ Lab 5 (transfer + self-bias + verification) ทำเสร็จใน 3 ชั่วโมง และให้หลักฐานผลรันที่ตรวจสอบได้

## AI Review
(เติมใน Step 2 หลังใช้ OpenCode/Superpowers review)
- ข้อเสนอจาก AI:
- สิ่งที่ฉันเห็นด้วย/ไม่เห็นด้วยและเหตุผล:
