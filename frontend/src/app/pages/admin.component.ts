import { Component, OnInit, inject } from '@angular/core';
import { CurrencyPipe, DatePipe } from '@angular/common';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { API_URL } from '../api';

interface ReservaAdmin {
  id: number; numero: number; confirmado: boolean; criado_em: string;
  usuario_id: number; nome: string; telefone: string; valor_unitario: string | number;
}

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [DatePipe, CurrencyPipe],
  template: `
    <div class="card">
      <h2>Reservas</h2>
      @if (erro) { <p class="erro">{{ erro }}</p> }
      @if (!reservas.length) { <p>Nenhuma reserva.</p> }
      <div class="tabela">
        @for (r of reservas; track r.id) {
          <div class="linha">
            <div><strong>Nº {{ r.numero }}</strong>
              <span [class]="r.confirmado ? 'ok' : 'pend'">{{ r.confirmado ? 'Confirmada' : 'Pendente' }}</span></div>
            <div>{{ r.nome }}</div>
            <div>Tel: {{ r.telefone }}</div>
            <div>{{ valor(r) | currency: 'BRL' }}</div>
            <div class="data">{{ r.criado_em | date: 'dd/MM/yyyy HH:mm' }}</div>
            <div class="acoes">
              @if (!r.confirmado) { <button class="verde" (click)="aprovar(r.id)">Aprovar</button> }
              <button class="vermelho" (click)="rejeitar(r.id)">Rejeitar</button>
            </div>
          </div>
        }
      </div>
    </div>
  `,
  styles: [`
    .linha { display: grid; grid-template-columns: 1fr; gap: 4px; padding: 12px 0; border-bottom: 1px solid #e5e7eb; }
    .acoes { display: flex; gap: 8px; }
    .pend { color: #b45309; margin-left: 8px; }
    .data { color: #6b7280; font-size: .85rem; }
    @media (min-width: 720px) {
      .linha { grid-template-columns: 1.2fr 1.4fr 1.2fr .8fr 1fr auto; align-items: center; gap: 12px; }
    }
  `],
})
export class AdminComponent implements OnInit {
  private http = inject(HttpClient);
  reservas: ReservaAdmin[] = [];
  erro = '';

  ngOnInit() { this.carregar(); }

  valor(r: ReservaAdmin) { return Number(r.valor_unitario); }

  carregar() {
    this.http.get<ReservaAdmin[]>(`${API_URL}/admin/reservas`).subscribe({
      next: (r) => (this.reservas = r),
      error: (e) => this.falha(e),
    });
  }

  aprovar(id: number) { this.acao(`${API_URL}/admin/reservas/${id}/aprovar`); }

  rejeitar(id: number) {
    if (confirm('Rejeitar esta reserva e liberar o número?')) this.acao(`${API_URL}/admin/reservas/${id}/rejeitar`);
  }

  private acao(url: string) {
    this.http.post(url, {}).subscribe({ next: () => this.carregar(), error: (e) => this.falha(e) });
  }

  private falha(e: HttpErrorResponse) {
    this.erro = typeof e.error?.detail === 'string' ? e.error.detail : 'Erro na operação.';
    this.carregar();
  }
}
