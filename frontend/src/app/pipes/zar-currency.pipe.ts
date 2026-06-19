import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'zarCurrency',
  standalone: true,
})
export class ZarCurrencyPipe implements PipeTransform {
  transform(value: number | null | undefined): string {
    if (value === null || value === undefined) {
      return 'R 0.00';
    }
    const formatted = value.toLocaleString('en-ZA', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
    return `R ${formatted}`;
  }
}
