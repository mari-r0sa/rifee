import { Component, OnInit, inject } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { API_URL } from '../api';

interface Numero { numero: number; estado: 'disponivel' | 'ocupado'; minha: boolean; }
interface Mapa { numeros: Numero[]; minhas_reservas: number[]; }

@Component({
  selector: 'app-numeros',
  standalone: true,
  template: `
    <div class="card">
      <h2>Números da rifa (1 a 300)</h2>
      <p class="legenda">
        <span class="n disponivel">Disponível</span>
        <span class="n ocupado">Ocupado</span>
        <span class="n minha">Meu número</span>
      </p>
      @if (mensagem) { <p [class]="erro ? 'erro' : 'ok'">{{ mensagem }}</p> }
      @if (minhas.length) { <p>Meus números: {{ minhas.join(', ') }}</p> }
      <div class="grade">
        @for (n of numeros; track n.numero) {
          <button class="n" [class.disponivel]="n.estado === 'disponivel'"
                  [class.ocupado]="n.estado === 'ocupado' && !n.minha" [class.minha]="n.minha"
                  [disabled]="n.estado !== 'disponivel'" (click)="reservar(n.numero)">
            {{ n.numero }}
          </button>
        }
      </div>
    </div>
  `,
  styles: [`
    .grade { display: grid; grid-template-columns: repeat(auto-fill, minmax(52px, 1fr)); gap: 6px; }
    .n { padding: 10px 4px; border-radius: 6px; text-align: center; font-size: .95rem; }
    .legenda { display: flex; gap: 8px; flex-wrap: wrap; }
    .legenda .n { padding: 4px 10px; color: #fff; }
    .disponivel { background: #16a34a; color: #fff; }
    .ocupado { background: #9ca3af; color: #fff; }
    .minha { background: #2563eb; color: #fff; }
    button.n:disabled { opacity: 1; }
  `],
})
export class NumerosComponent implements OnInit {
  private http = inject(HttpClient);
  numeros: Numero[] = [];
  minhas: number[] = [];
  mensagem = '';
  erro = false;

  ngOnInit() { this.carregar(); }

  carregar() {
    this.http.get<Mapa>(`${API_URL}/numeros`).subscribe((m) => {
      this.numeros = m.numeros;
      this.minhas = m.minhas_reservas;
    });
  }

  reservar(numero: number) {
    this.http.post(`${API_URL}/reservas`, { numero }).subscribe({
      next: () => {
        this.erro = false;
        this.mensagem = `Número ${numero} pré-reservado. Aguarde a aprovação em até 3 dias.`;
        this.carregar();
      },
      error: (e: HttpErrorResponse) => {
        this.erro = true;
        this.mensagem = typeof e.error?.detail === 'string' ? e.error.detail : 'Não foi possível reservar.';
        this.carregar();
      },
    });
  }
}
