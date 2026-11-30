import { Component, OnInit, inject } from '@angular/core';
import { CurrencyPipe } from '@angular/common';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { API_URL } from '../api';

interface Numero { numero: number; estado: 'disponivel' | 'ocupado'; minha: boolean; }
// O backend envia valores monetários (Decimal) como texto; convertemos com Number().
interface Mapa {
  numeros: Numero[]; minhas_reservas: number[];
  valor_unitario: string | number; pendentes: number; total_devido: string | number;
}
interface ReservaLote { quantidade: number; valor_unitario: string | number; valor_total: string | number; }

@Component({
  selector: 'app-numeros',
  standalone: true,
  imports: [CurrencyPipe],
  template: `
    <div class="card">
      <h2>Números da rifa (1 a 300)</h2>
      <p>Valor por número: <strong>{{ valorUnitario | currency: 'BRL' }}</strong></p>
      <p class="legenda">
        <span class="n disponivel">Disponível</span>
        <span class="n selecionado">Selecionado</span>
        <span class="n ocupado">Ocupado</span>
        <span class="n minha">Meu número</span>
      </p>
      @if (mensagem) { <p [class]="erro ? 'erro' : 'ok'">{{ mensagem }}</p> }
      @if (minhas.length) {
        <p>Meus números: {{ minhas.join(', ') }}</p>
        @if (pendentes > 0) {
          <p class="aviso">Você deve ao administrador <strong>{{ totalDevido | currency: 'BRL' }}</strong>
            ({{ pendentes }} × {{ valorUnitario | currency: 'BRL' }}) pelas reservas pendentes.</p>
        }
      }
      <div class="grade">
        @for (n of numeros; track n.numero) {
          <button class="n" [class.disponivel]="n.estado === 'disponivel' && !selecionados.has(n.numero)"
                  [class.selecionado]="selecionados.has(n.numero)"
                  [class.ocupado]="n.estado === 'ocupado' && !n.minha" [class.minha]="n.minha"
                  [disabled]="n.estado !== 'disponivel'" (click)="alternar(n.numero)">
            {{ n.numero }}
          </button>
        }
      </div>
    </div>
    @if (selecionados.size) {
      <div class="resumo card">
        <div>
          <div>{{ selecionados.size }} número(s): {{ listaSelecionados() }}</div>
          <div>{{ selecionados.size }} × {{ valorUnitario | currency: 'BRL' }} =
            <strong>{{ valorUnitario * selecionados.size | currency: 'BRL' }}</strong></div>
        </div>
        <div class="botoes">
          <button class="cinza" (click)="limpar()">Limpar</button>
          <button [disabled]="enviando" (click)="reservar()">Reservar</button>
        </div>
      </div>
    }
  `,
  styles: [`
    .grade { display: grid; grid-template-columns: repeat(auto-fill, minmax(52px, 1fr)); gap: 6px; }
    .n { padding: 10px 4px; border-radius: 6px; text-align: center; font-size: .95rem; }
    .legenda { display: flex; gap: 8px; flex-wrap: wrap; }
    .legenda .n { padding: 4px 10px; color: #fff; }
    .disponivel { background: #16a34a; color: #fff; }
    .selecionado { background: #f59e0b; color: #fff; }
    .ocupado { background: #9ca3af; color: #fff; }
    .minha { background: #2563eb; color: #fff; }
    button.n:disabled { opacity: 1; }
    .aviso { background: #fef3c7; padding: 8px; border-radius: 6px; }
    .resumo { position: sticky; bottom: 8px; margin-top: 12px; display: flex; flex-wrap: wrap;
              gap: 12px; justify-content: space-between; align-items: center; }
    .botoes { display: flex; gap: 8px; }
  `],
})
export class NumerosComponent implements OnInit {
  private http = inject(HttpClient);
  numeros: Numero[] = [];
  minhas: number[] = [];
  selecionados = new Set<number>();
  valorUnitario = 0;
  pendentes = 0;
  totalDevido = 0;
  mensagem = '';
  erro = false;
  enviando = false;

  ngOnInit() { this.carregar(); }

  carregar() {
    this.http.get<Mapa>(`${API_URL}/numeros`).subscribe((m) => {
      this.numeros = m.numeros;
      this.minhas = m.minhas_reservas;
      this.valorUnitario = Number(m.valor_unitario);
      this.pendentes = m.pendentes;
      this.totalDevido = Number(m.total_devido);
      // descarta da seleção números que ficaram indisponíveis
      const livres = new Set(m.numeros.filter((n) => n.estado === 'disponivel').map((n) => n.numero));
      this.selecionados = new Set([...this.selecionados].filter((n) => livres.has(n)));
    });
  }

  alternar(numero: number) {
    const novo = new Set(this.selecionados);
    if (!novo.delete(numero)) novo.add(numero);
    this.selecionados = novo;
  }

  limpar() { this.selecionados = new Set(); }

  listaSelecionados() { return [...this.selecionados].sort((a, b) => a - b).join(', '); }

  reservar() {
    this.enviando = true;
    const numeros = [...this.selecionados].sort((a, b) => a - b);
    this.http.post<ReservaLote>(`${API_URL}/reservas`, { numeros }).subscribe({
      next: (r) => {
        this.enviando = false;
        this.erro = false;
        const total = Number(r.valor_total).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
        this.mensagem = `${r.quantidade} número(s) pré-reservado(s). Total a pagar ao administrador: ${total}. ` +
          'A reserva expira em 3 dias se não for aprovada.';
        this.selecionados = new Set();
        this.carregar();
      },
      error: (e: HttpErrorResponse) => {
        this.enviando = false;
        this.erro = true;
        this.mensagem = typeof e.error?.detail === 'string' ? e.error.detail : 'Não foi possível reservar.';
        this.carregar();
      },
    });
  }
}
