"""
Demo: đo một ảnh bằng baseline và bằng phương pháp của nhóm (P), lưu ảnh 5 bước.

Chạy (đứng ở thư mục gốc):
  python demo.py                                   # ảnh mặc định: vật vuông v4 (80 x 80 mm), 30 độ, ảnh thật
  python demo.py data/dataset_that/eval/tang3_nang_35-55/v3_t50_doc.jpg
  python demo.py duong/dan/anh_bat_ky.jpg          # ảnh tự chụp mới (không có nhãn thì chỉ in số đo)
  thêm --hien để mở cửa sổ xem ảnh (bấm phím bất kỳ để đóng)
"""
import argparse
import csv
import os

import cv2
import numpy as np

from src import baseline, phuong_phap

MAC_DINH = 'data/dataset_that/eval/tang2_trungbinh_15-35/v4_t30_doc.jpg'


def tim_nhan(duong_dan):
    # Tìm dòng nhãn của ảnh trong labels.csv của bộ dữ liệu chứa nó (nếu có)
    p = os.path.normpath(duong_dan).replace('\\', '/')
    for bo in ('data/dataset_that', 'data/dataset_vat_phang', 'data/mau'):
        if p.startswith(bo + '/') and os.path.exists(os.path.join(bo, 'labels.csv')):
            ten = p[len(bo) + 1:]
            with open(os.path.join(bo, 'labels.csv'), encoding='utf-8') as f:
                for h in csv.DictReader(f):
                    if h['file'] == ten:
                        return h
    return None


def ghep_ngang(cac_anh, cao=600):
    # Đưa các ảnh về cùng chiều cao rồi ghép ngang, có khoảng trắng ở giữa
    ra = []
    for a in cac_anh:
        a = cv2.resize(a, (int(a.shape[1] * cao / a.shape[0]), cao))
        ra += [a, np.full((cao, 15, 3), 255, np.uint8)]
    return np.hstack(ra[:-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('anh', nargs='?', default=MAC_DINH)
    ap.add_argument('--hien', action='store_true')
    a = ap.parse_args()

    anh = cv2.imdecode(np.fromfile(a.anh, np.uint8), cv2.IMREAD_COLOR)
    if anh is None:
        print('Không đọc được ảnh:', a.anh)
        return
    nhan = tim_nhan(a.anh)
    print('Ảnh:', a.anh, f'({anh.shape[1]} x {anh.shape[0]} px)')
    if nhan:
        print(f"Kích thước thật: {float(nhan['dai_mm']):.1f} x {float(nhan['rong_mm']):.1f} mm, "
              f"góc nghiêng {float(nhan['theta_deg']):.0f} độ, đặt {nhan['huong']}")

    for ten, ham in (('Baseline', baseline.do_kich_thuoc), ('Phương pháp P', phuong_phap.do_kich_thuoc)):
        dai, rong, tg = ham(anh)
        if dai is None:
            print(f'{ten:14s}: không đo được')
            continue
        dong = f'{ten:14s}: {dai:6.1f} x {rong:5.1f} mm'
        if nhan:
            dong += f"   sai số dài {dai - float(nhan['dai_mm']):+6.1f}, rộng {rong - float(nhan['rong_mm']):+5.1f} mm"
        print(dong)
        os.makedirs('results/demo', exist_ok=True)
        goc_ten = os.path.splitext(os.path.basename(a.anh))[0]
        ra = f"results/demo/{goc_ten}_{'baseline' if ten == 'Baseline' else 'P'}.jpg"
        hinh = ghep_ngang(list(tg.values()))
        cv2.imencode('.jpg', hinh)[1].tofile(ra)
        print(f'{"":14s}  các bước ({", ".join(tg.keys())}) lưu ở {ra}')
        if a.hien:
            cv2.imshow(ten, cv2.resize(hinh, None, fx=0.6, fy=0.6))
    if a.hien:
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
