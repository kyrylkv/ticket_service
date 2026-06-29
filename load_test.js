import http from 'k6/http';
import { check } from 'k6';

// Налаштування: 100 одночасних користувачів роблять по 1 запиту
export const options = {
  scenarios: {
    race_condition_test: {
      executor: 'per-vu-iterations',
      vus: 100,
      iterations: 1,
      maxDuration: '10s',
    },
  },
};

export default function () {
  // ТУТ ВКАЖИ СВІЙ URL ТА ID МІСЦЯ
  const url = 'http://54.205.214.74:8000/concerts/1/152/';
  
  // Відправляємо POST-запит
  const res = http.post(url);

  // Перевіряємо статуси відповідей
  check(res, {
    'Success (Бронь пройшла)': (r) => r.status === 200 || r.status === 302,
    'Failed (Місце зайняте / Помилка)': (r) => r.status === 400 || r.status === 403 || r.status === 409,
  });
}