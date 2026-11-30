import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { tap } from 'rxjs';
import { API_URL } from './api';

export interface Usuario { id: number; nome: string; telefone: string; admin: boolean; }
interface TokenResposta { token: string; expira_em_horas: number; usuario: Usuario; }

const CHAVE = 'rifas_sessao';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private router = inject(Router);

  login(telefone: string, senha: string) {
    return this.http.post<TokenResposta>(`${API_URL}/auth/login`, { telefone, senha }).pipe(
      tap((r) =>
        localStorage.setItem(
          CHAVE,
          JSON.stringify({
            token: r.token,
            usuario: r.usuario,
            expiraEm: Date.now() + r.expira_em_horas * 3600 * 1000,
          }),
        ),
      ),
    );
  }

  cadastrar(nome: string, telefone: string, senha: string) {
    return this.http.post<Usuario>(`${API_URL}/auth/cadastro`, { nome, telefone, senha });
  }

  private sessao(): { token: string; usuario: Usuario; expiraEm: number } | null {
    const bruto = localStorage.getItem(CHAVE);
    if (!bruto) return null;
    try {
      const s = JSON.parse(bruto);
      if (Date.now() >= s.expiraEm) {
        localStorage.removeItem(CHAVE);
        return null;
      }
      return s;
    } catch {
      localStorage.removeItem(CHAVE);
      return null;
    }
  }

  get token(): string | null { return this.sessao()?.token ?? null; }
  get usuario(): Usuario | null { return this.sessao()?.usuario ?? null; }
  get autenticado(): boolean { return this.sessao() !== null; }
  get admin(): boolean { return this.usuario?.admin === true; }

  logout() {
    localStorage.removeItem(CHAVE);
    this.router.navigate(['/login']);
  }
}
