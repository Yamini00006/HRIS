export const COMPANY_ESTABLISHMENT_DATE = '2025-01-01';

export const nameOnly = value => value.replace(/[^A-Za-z ]/g, '').replace(/\s{2,}/g, ' ');
export const trimText = value => value.replace(/^\s+/, '');
export const validName = value => /^[A-Za-z]+(?: [A-Za-z]+)*$/.test(value.trim());
export const validEmail = value => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim());
export const validEmployeeCode = value => /^[A-Za-z0-9_-]{2,30}$/.test(value.trim());
export const validPeriodName = value => /^[A-Za-z0-9][A-Za-z0-9 ._-]{0,49}$/.test(value.trim());
export const dateBefore = (a, b) => Boolean(a && b && a < b);
