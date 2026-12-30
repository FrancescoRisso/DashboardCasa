/*

description:
  
  
state:
  - 
  
props:
  - arrange (row|col)
  
functions:
  - 
  
imported into:
  - 
  
dependences:
  - 
  
*/

import React from "react";
import AdaptiveFontSize from "../AdaptiveFontSize";
import CyclicAction from "../CyclicAction";
import apiCall from "../api";
import { Link } from "react-router-dom";
import ErrNullVal from "./ErrNullVal";
import get_icon from "./OnOffIcon";

const pages = [
	{ name: "Riscaldamento", link: "/heating", heating: true },
	{ name: "Raffreddamento", link: "/cooling", heating: false },
];

class MainPageHeatingSummary extends React.Component {
	constructor(props) {
		super(props);
		this.state = {
			mode: undefined,
			on: undefined,
		};
	}

	load_mode = () => {
		apiCall("/summerWinterMode")
			.then(data => this.setState({ mode: data }))
			.catch(err => this.setState({ mode: "Error" }));
	};

	load_status = () => {
		apiCall("/heatingStatus")
			.then(data => this.setState({ on: data }))
			.catch(err => this.setState({ on: "Error" }));
	};

	toggle_mode = () => {
		apiCall("/toggleSummerWinterMode").then(() => {
			this.load_mode();
			this.load_status();
		});
	};

	render() {
		const page = this.state.mode === "winter" ? pages[0] : pages[1];
		const horiz = this.props.arrange === "row";

		return (
			<>
				<CyclicAction action={this.load_status} firstWait={() => null} time={60 /* Every min */} />
				<CyclicAction action={this.load_mode} firstWait={() => null} time={60 /* Every min */} />

				<div className={`py-2 mx-auto ${horiz ? "row h-15" : "h-20"}`}>
					<div className={`m-0 p-0 ${horiz ? "col-6 pr-1 h-100percent" : "pb-1 h-50percent"}`}>
						<button className="w-100percent h-100percent btn btn-primary" onClick={this.toggle_mode}>
							<ErrNullVal
								val={this.state.mode}
								display={
									<AdaptiveFontSize
										className="text-center mb-0"
										text={`Modalità ${this.state.mode === "winter" ? "invernale" : "estiva"}`}
										group={"titles-onOff"}
										recalc={this.state.updateFontSize}
									/>
								}
							/>
						</button>
					</div>
					<div className={`m-0 p-0 ${horiz ? "col-6 pl-1 h-100percent" : "pt-1 h-50percent"}`}>
						<Link to={page.link}>
							<button className="w-100percent h-100percent btn btn-primary">
								<AdaptiveFontSize
									className="text-center mb-0"
									text={page.name}
									group={"titles-onOff"}
									icon={get_icon(page.heating, this.state.on)}
									recalc={this.state.updateFontSize}
								/>
							</button>
						</Link>
					</div>
				</div>
			</>
		);
	}
}

export default MainPageHeatingSummary;
